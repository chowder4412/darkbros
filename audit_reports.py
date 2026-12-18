"""Import security reports and compare snapshots without running scanners."""

from contextlib import closing
from dataclasses import dataclass, field
import json
from pathlib import Path
import re
import sqlite3


MAX_REPORT_BYTES = 16 * 1024 * 1024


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
                summaries.append((snapshot, previous is not None, new, repeated, [before[k] for k in sorted(absent)]))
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
                print(f"  [{group}] {snapshot.findings[key]}")
        for finding in absent:
            print(f"  [No longer reported] {finding}")
        if not snapshot.complete and comparable:
            print("  Missing findings were not evaluated because this report is incomplete.")

    categories = {snapshot.category for snapshot in snapshots.values()}
    for category in ("Source", "Dependencies"):
        if category not in categories:
            print(f"{category} — no report imported in this run.")
    print("Runtime — not assessed. A finding no longer reported is not a verified fix.")
    return 0
