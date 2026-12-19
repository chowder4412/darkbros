# Fix verification

1. Expose stable finding IDs derived from the existing scanner and finding keys. Reuse the project’s SQLite database and preserve existing snapshots.
2. Let a developer link a finding to a full fix commit and one named regression test. A replacement fix starts with no retest evidence, and earlier evidence stays in history.
3. Import the named test’s outcome from pytest-compatible JUnit XML. Require the reported tested commit to match the linked fix. Record the environment, import time and report SHA-256 locally.
4. Show scanner coverage and retest evidence separately. A passing regression test supports the behavior it checks at that revision. Report failed, errored and skipped tests explicitly. Reject missing or ambiguous test cases.
5. Validate the full CLI workflow and compatibility with existing data. Follow-up work can add CI provenance and automatically import evidence from a trusted pipeline.

Run defensive regression tests in the project’s established test environment. For example, check that a standard account receives a denial when it requests an admin-only operation. Darkbros imports the outcome and leaves execution to the project or its CI. Keep the original JUnit report with the build artifacts so reviewers can compare its digest with the recorded evidence.
