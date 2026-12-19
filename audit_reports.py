"""Import security reports and compare snapshots without running scanners."""

from contextlib import closing
from dataclasses import dataclass, field
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import xml.etree.ElementTree as ET


MAX_REPORT_BYTES = 16 * 1024 * 1024


def _finding_id(scanner, key):
    identity = json.dumps([scanner, key]).encode()
    return hashlib.sha256(identity).hexdigest()[:20]


@dataclass
class Snapshot:
    category: str
    tool: str
    variant: str = ""
    complete: bool = True
    findings: dict[str, str] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    @property
    def key(self):
        return json.dumps([self.category, self.tool, self.variant])


def _object(value):
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object in the report.")
    return value


def _array(value):
    if not isinstance(value, list):
        raise ValueError("Expected a JSON array in the report.")
    return value


def _required_text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("A required report identifier is missing.")
    return value


def _display(value):
    return "".join(char if char.isprintable() else " " for char in str(value))[:500]


def _dependency_snapshot(report):
    snapshot = Snapshot("Dependencies", "pip-audit")
    dependencies = _array(report.get("dependencies")) if isinstance(report, dict) else _array(report)
    for entry in dependencies:
        dependency = _object(entry)
        name = _required_text(dependency.get("name"))
        if "skip_reason" in dependency:
            snapshot.complete = False
            snapshot.notes.append(f"Skipped {_display(name)}: {_display(dependency['skip_reason'])}")
            continue
        version = _required_text(dependency.get("version"))
        for item in _array(dependency.get("vulns")):
            advisory = _object(item)
            identifier = _required_text(advisory.get("id"))
            fixes = [_required_text(v) for v in _array(advisory.get("fix_versions", []))]
            package = re.sub(r"[-_.]+", "-", name).lower()
            key = json.dumps([package, identifier.upper()])
            fixed = ", ".join(fixes) if fixes else "none listed"
            snapshot.findings[key] = _display(f"{name} {version} | {identifier} | Fix versions: {fixed}")
    return snapshot


def _source_snapshot(value):
    run = _object(value)
    driver = _object(_object(run.get("tool")).get("driver"))
    name = _required_text(driver.get("name"))
    automation = _object(run.get("automationDetails", {})).get("id", "")
    variant = _required_text(automation).rpartition("/")[0] if automation else ""
    invocations = _array(run.get("invocations", []))
    complete = bool(invocations) and all(
        _object(item).get("executionSuccessful") is True for item in invocations
    )
    snapshot = Snapshot("Source", name, variant, complete)
    if not complete:
        snapshot.notes.append("Successful scanner execution was not recorded.")
    if "results" not in run:
        snapshot.complete = False
        snapshot.notes.append("No results array was included.")
    artifacts = _array(run.get("artifacts", []))
    for item in _array(run.get("results", [])):
        result = _object(item)
        if result.get("kind", "fail") not in ("fail", "review", "open"):
            continue
        rule = _required_text(result.get("ruleId"))
        locations = _array(result.get("locations", []))
        physical = _object(_object(locations[0]).get("physicalLocation", {})) if locations else {}
        artifact = _object(physical.get("artifactLocation", {}))
        index = artifact.get("index")
        if "uri" not in artifact and type(index) is int and 0 <= index < len(artifacts):
            artifact = _object(_object(artifacts[index]).get("location", {}))
        uri = artifact.get("uri", "(no file)")
        region = _object(physical.get("region", {}))
        line = region.get("startLine")
        column = region.get("startColumn")
        where = f"{uri}:{line}" if type(line) is int else uri
        message = _object(result.get("message", {})).get("text", "")
        level = result.get("level", "warning")
        fingerprint = _object(result.get("partialFingerprints", {})).get("primaryLocationLineHash")
        position = fingerprint if isinstance(fingerprint, str) and fingerprint else [line, column, message]
        key = json.dumps([rule, artifact.get("uriBaseId"), uri, position], sort_keys=True)
        snapshot.findings[key] = _display(f"{rule} | {level} | {where} | {message}")
    return snapshot


def _read_snapshots(path):
    if not path.is_file():
        raise ValueError("Provide a local report file.")
    with path.open("rb") as report:
        data = report.read(MAX_REPORT_BYTES + 1)
    if len(data) > MAX_REPORT_BYTES:
        raise ValueError("Report exceeds the 16 MiB limit.")
    payload = json.loads(data)
    if isinstance(payload, dict) and payload.get("version") == "2.1.0":
        runs = _array(payload.get("runs"))
        if not runs:
            raise ValueError("SARIF contains no runs.")
        return [_source_snapshot(run) for run in runs]
    return [_dependency_snapshot(payload)]


def import_audit_reports(paths, scope, database):
    """Save a validated batch locally and compare like-for-like reports."""
    snapshots = {}
    for path in map(Path, paths):
        try:
            for snapshot in _read_snapshots(path):
                if snapshot.key in snapshots:
                    raise ValueError("Duplicate scanner/category in this import batch. Import runs separately.")
                snapshots[snapshot.key] = snapshot
        except (OSError, ValueError, RecursionError) as error:
            print(f"Could not import {_display(path)}: {_display(error)}")
            return 2

    summaries = []
    try:
        with closing(sqlite3.connect(database)) as connection, connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS audit_runs (
                    id INTEGER PRIMARY KEY, scope TEXT NOT NULL, scanner TEXT NOT NULL,
                    complete INTEGER NOT NULL, findings TEXT NOT NULL, notes TEXT NOT NULL,
                    imported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )"""
            )
            connection.execute("BEGIN IMMEDIATE")
            for key, snapshot in snapshots.items():
                previous = connection.execute(
                    """SELECT findings FROM audit_runs
                       WHERE scope = ? AND scanner = ? AND complete = 1 ORDER BY id DESC LIMIT 1""",
                    (scope, key),
                ).fetchone()
                before = json.loads(previous[0]) if previous else {}
                current = snapshot.findings
                new = current.keys() - before.keys()
                repeated = current.keys() & before.keys()
                absent = before.keys() - current.keys() if snapshot.complete else set()
                connection.execute(
                    "INSERT INTO audit_runs (scope, scanner, complete, findings, notes) VALUES (?, ?, ?, ?, ?)",
                    (scope, key, snapshot.complete, json.dumps(current), json.dumps(snapshot.notes)),
                )
                summaries.append((snapshot, previous is not None, new, repeated, {k: before[k] for k in sorted(absent)}))
    except (sqlite3.Error, ValueError) as error:
        print(f"Could not save audit snapshots: {_display(error)}")
        return 2

    print(f"Saved audit snapshots in {_display(database)} for scope {_display(scope)}.")
    for snapshot, comparable, new, repeated, absent in summaries:
        status = "imported" if snapshot.complete else "partial or unverified"
        label = " / ".join(filter(None, (snapshot.category, snapshot.tool, snapshot.variant)))
        print(f"\n{_display(label)} — {status}")
        if comparable and snapshot.complete:
            print(f"{len(new)} new, {len(repeated)} still reported, {len(absent)} no longer reported.")
        elif comparable:
            print(f"{len(new)} new, {len(repeated)} still reported.")
        else:
            print(f"{len(new)} reported; no earlier complete snapshot in this scope.")
        for note in snapshot.notes:
            print(f"  {note}")
        for keys, group in ((new, "New" if comparable else "Reported"), (repeated, "Still reported")):
            for key in sorted(keys):
                print(f"  [{group}] {snapshot.findings[key]} ({_finding_id(snapshot.key, key)})")
        for key, finding in absent.items():
            print(f"  [No longer reported] {finding} ({_finding_id(snapshot.key, key)})")
        if not snapshot.complete and comparable:
            print("  Missing findings were not evaluated because this report is incomplete.")

    categories = {snapshot.category for snapshot in snapshots.values()}
    for category in ("Source", "Dependencies"):
        if category not in categories:
            print(f"{category} — no report imported in this run.")
    print("Runtime — not assessed. A finding no longer reported is not a verified fix.")
    return 0


class _JUnitTreeBuilder(ET.TreeBuilder):
    def doctype(self, name, public_id, system_id):
        raise ValueError("JUnit reports must not contain a document type declaration.")


def _read_retest(path, selector):
    path = Path(path)
    if not path.is_file():
        raise ValueError("Provide a local JUnit report file.")
    with path.open("rb") as report:
        data = report.read(MAX_REPORT_BYTES + 1)
    if len(data) > MAX_REPORT_BYTES:
        raise ValueError("JUnit report exceeds the 16 MiB limit.")
    root = ET.fromstring(data, parser=ET.XMLParser(target=_JUnitTreeBuilder()))
    if root.tag not in {"testsuite", "testsuites"}:
        raise ValueError("Expected a pytest-compatible JUnit XML report.")
    classname, name = selector.split("::", 1)
    cases = [
        case for case in root.iter("testcase")
        if case.get("classname", "") == classname and case.get("name") == name
    ]
    if len(cases) != 1:
        raise ValueError("The report must contain exactly one matching test case.")
    case = cases[0]
    if set(case.attrib) & {"status", "result"} or any(
        child.tag not in {"error", "failure", "skipped", "system-out", "system-err", "properties"}
        for child in case
    ):
        raise ValueError("The matching test uses an unsupported JUnit outcome format.")
    outcome = next((label for tag, label in (
        ("error", "error"), ("failure", "failed"), ("skipped", "skipped"),
    ) if case.find(tag) is not None), "passed")
    return outcome, hashlib.sha256(data).hexdigest()


def _commit_id(value):
    if not re.fullmatch(r"(?:[0-9a-fA-F]{40}|[0-9a-fA-F]{64})", value):
        raise ValueError("Use a full Git commit ID for the revision.")
    return value.lower()


def _known_findings(connection, scope):
    findings = {}
    for scanner, payload in connection.execute(
        "SELECT scanner, findings FROM audit_runs WHERE scope = ? ORDER BY id DESC", (scope,)
    ):
        for key, description in json.loads(payload).items():
            findings.setdefault(_finding_id(scanner, key), description)
    return findings


def manage_retests(database, scope, *, link=None, record=None):
    """List findings, link a fix and test, or record one externally run test."""
    try:
        if not database.is_file():
            raise ValueError("Import an audit report from this project directory first.")
        if link:
            finding, revision, selector = link
            revision = _commit_id(revision)
            separator = selector.partition("::")
            if not separator[1] or not separator[2] or len(selector) > 500 or not selector.isprintable():
                raise ValueError("Use a JUnit test selector in the form classname::name.")
        elif record:
            finding, report, revision, environment = record
            revision = _commit_id(revision)
            if not environment.strip() or not environment.isprintable() or len(environment) > 200:
                raise ValueError("Provide a test environment name of at most 200 characters.")

        with closing(sqlite3.connect(database)) as connection, connection:
            connection.execute("""CREATE TABLE IF NOT EXISTS audit_fixes (
                id INTEGER PRIMARY KEY, scope TEXT NOT NULL, finding TEXT NOT NULL,
                revision TEXT NOT NULL, test TEXT NOT NULL
            )""")
            connection.execute("""CREATE TABLE IF NOT EXISTS audit_retests (
                id INTEGER PRIMARY KEY, fix_id INTEGER NOT NULL REFERENCES audit_fixes(id),
                environment TEXT NOT NULL, outcome TEXT NOT NULL, digest TEXT NOT NULL,
                recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (fix_id, environment, digest)
            )""")
            connection.execute("BEGIN IMMEDIATE")
            findings = _known_findings(connection, scope)
            if not (link or record):
                _show_retests(connection, scope, findings)
                return 0
            if finding not in findings:
                raise ValueError("Finding ID unknown in this scope. Use --audit-findings to list IDs.")
            latest = connection.execute(
                """SELECT id, revision, test FROM audit_fixes
                   WHERE scope = ? AND finding = ? ORDER BY id DESC LIMIT 1""", (scope, finding)
            ).fetchone()
            if link:
                if not latest or latest[1:] != (revision, selector):
                    connection.execute(
                        "INSERT INTO audit_fixes (scope, finding, revision, test) VALUES (?, ?, ?, ?)",
                        (scope, finding, revision, selector),
                    )
                message = f"Linked {finding} to commit {revision} and test {_display(selector)}."
            else:
                if not latest or latest[1] != revision:
                    raise ValueError("The tested revision must match the currently linked fix commit.")
                outcome, digest = _read_retest(report, latest[2])
                entry = connection.execute(
                    """INSERT OR IGNORE INTO audit_retests (fix_id, environment, outcome, digest)
                       VALUES (?, ?, ?, ?)""", (latest[0], environment, outcome, digest)
                )
                message = (
                    f"Recorded retest {outcome} for {finding}. Report SHA-256 {digest}"
                    if entry.rowcount else "This report was already recorded for this fix and environment."
                )
    except (OSError, ValueError, sqlite3.Error, ET.ParseError) as error:
        print(f"Could not process fix verification: {_display(error)}")
        return 2
    print(message)
    return 0


def _show_retests(connection, scope, findings):
    print(f"Findings in scope {_display(scope)} (includes previously reported findings)")
    if not findings:
        print("No findings in this scope.")
    for finding, description in sorted(findings.items()):
        print(f"{finding}  {description}")
        fixes = connection.execute(
            """SELECT id, revision, test FROM audit_fixes
               WHERE scope = ? AND finding = ? ORDER BY id DESC""", (scope, finding)
        )
        for index, (fix_id, revision, test) in enumerate(fixes):
            label = "Current fix" if index == 0 else "Previous fix"
            print(f"  {label} {revision}  {_display(test)}")
            evidence = connection.execute(
                """SELECT environment, outcome, digest, recorded_at FROM audit_retests
                   WHERE fix_id = ? ORDER BY id DESC""", (fix_id,)
            ).fetchall()
            if not evidence:
                print("    No retest evidence recorded.")
            for environment, outcome, digest, recorded_at in evidence:
                print(f"    {outcome} | {_display(environment)} | {recorded_at} UTC | SHA-256 {digest}")
