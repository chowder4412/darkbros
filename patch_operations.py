"""Preview and apply a user-selected patch without involving the chat model."""

from pathlib import Path
import shutil
import subprocess


MAX_PATCH_BYTES = 64 * 1024


def apply_local_patch(path, directory, *, show, approve):
    """Check and apply an approved text patch to the current Git worktree."""
    git = shutil.which("git")
    if git is None:
        show("Git is required to apply a patch.")
        return 2
    try:
        root = subprocess.run(
            [git, "rev-parse", "--show-toplevel"], cwd=directory,
            capture_output=True, timeout=15, check=True,
        )
        directory = Path(root.stdout.decode("utf-8").strip())
        path = Path(path)
        if not path.is_file():
            raise ValueError("Choose a local patch file.")
        with path.open("rb") as source:
            data = source.read(MAX_PATCH_BYTES + 1)
        if not data or len(data) > MAX_PATCH_BYTES:
            raise ValueError("Use a nonempty patch of no more than 64 KiB.")
        preview = data.decode("utf-8").replace("\r\n", "\n")
        if any(not char.isprintable() and char not in "\t\n" for char in preview):
            raise ValueError("The patch contains control characters that cannot be previewed.")
        if any(line == "GIT binary patch" for line in preview.splitlines()):
            raise ValueError("Only text patches can be applied.")

        command = [git, "apply"]
        check = subprocess.run(
            [*command, "--check", "-"], cwd=directory, input=data,
            capture_output=True, timeout=15,
        )
        if check.returncode != 0:
            show(f"Patch check failed. No files changed.\n{_git_message(check.stderr)}")
            return 2
        show(f"Working tree: {directory}\n\n{preview}")
        if not approve():
            show("Patch declined. No files changed.")
            return 1

        applied = subprocess.run(
            [*command, "-"], cwd=directory, input=data,
            capture_output=True, timeout=15,
        )
        if applied.returncode:
            show(f"Git could not apply the patch.\n{_git_message(applied.stderr)}")
            return 2
    except subprocess.CalledProcessError:
        show("Start Darkbros from a Git worktree to apply a patch.")
        return 2
    except UnicodeDecodeError:
        show("Use a UTF-8 text patch.")
        return 2
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        show(f"Patch operation could not complete. Check Git status before retrying.\n{error}")
        return 2
    show("Patch applied to the working tree. Review the diff and run the relevant tests.")
    return 0


def _git_message(output):
    return "".join(
        char if char.isprintable() or char in "\n\t" else " "
        for char in output.decode("utf-8", errors="replace")
    )[:4000].strip()
