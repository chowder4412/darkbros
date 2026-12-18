"""Local Python source review without importing the files being reviewed."""

import ast
from functools import partial
from io import BytesIO
from pathlib import Path
import tokenize


MAX_SOURCE_BYTES = 1024 * 1024
PROCESS_FUNCTIONS = {"run", "Popen", "call", "check_call", "check_output"}
HTTP_METHODS = {"get", "post", "put", "patch", "delete", "head", "options", "request"}


def _call_name(function, imports):
    if isinstance(function, ast.Name):
        return imports.get(function.id, function.id)
    if isinstance(function, ast.Attribute):
        parent = _call_name(function.value, imports)
        if parent:
            return f"{parent}.{function.attr}"
    return ""


def _review_call(call, imports):
    name = _call_name(call.func, imports)
    module, _, method = name.rpartition(".")
    arguments = {
        keyword.arg: keyword.value.value
        for keyword in call.keywords
        if isinstance(keyword.value, ast.Constant)
    }
    if name in {"eval", "exec", "builtins.eval", "builtins.exec"}:
        return "Dynamic code execution. Prefer parsing a constrained input format."
    if name == "os.system" or (
        module == "subprocess" and method in PROCESS_FUNCTIONS and arguments.get("shell") is True
    ):
        return "Shell invocation. Review argument origins and prefer an argument list."
    if name in {"pickle.load", "pickle.loads", "yaml.unsafe_load"}:
        return "Deserialization can execute code. Use a data-only format for untrusted inputs."
    if (
        module in {"requests", "httpx"}
        and method in HTTP_METHODS | {"Client", "AsyncClient"}
        and arguments.get("verify") is False
    ):
        return "TLS certificate verification disabled. Use a trusted CA or certificate bundle."
    return None


def audit_files(paths, *, output=None, root=None):
    """Print file locations and review notes, with exit codes suitable for CI."""
    findings = 0
    failures = 0
    report = partial(print, file=output)
    for path in map(Path, paths):
        label = ascii(str(path.relative_to(root) if root is not None else path))
        try:
            if path.suffix.lower() != ".py" or not path.is_file():
                report(f"{label}  Skipped (expected a regular .py file).")
                failures += 1
                continue
            with path.open("rb") as source:
                data = source.read(MAX_SOURCE_BYTES + 1)
            if len(data) > MAX_SOURCE_BYTES:
                report(f"{label}  Skipped (file exceeds the 1 MiB review limit).")
                failures += 1
                continue
            encoding, _ = tokenize.detect_encoding(BytesIO(data).readline)
            tree = ast.parse(data.decode(encoding))
        except SyntaxError as error:
            report(f"{label}:{error.lineno or 1}  Could not parse Python source or its encoding declaration.")
            failures += 1
            continue
        except (OSError, ValueError):
            report(f"{label}  Skipped (could not read or decode file).")
            failures += 1
            continue

        imports = {}
        nodes = list(ast.walk(tree))
        for node in nodes:
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports[alias.asname or alias.name.split(".")[0]] = (
                        alias.name if alias.asname else alias.name.split(".")[0]
                    )
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                for alias in node.names:
                    imports[alias.asname or alias.name] = f"{node.module}.{alias.name}"

        calls = (node for node in nodes if isinstance(node, ast.Call))
        for call in sorted(calls, key=lambda node: node.lineno):
            if note := _review_call(call, imports):
                report(f"{label}:{call.lineno}  {note}")
                findings += 1

    report(f"{findings} review item(s), {failures} skipped file(s). Manual verification required.")
    if failures:
        return 2
    return int(findings > 0)
