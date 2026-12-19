# Verify a TLS configuration fix

This walkthrough uses a mock HTTP client and sends no traffic. Use a disposable Git repository with Python, pytest and Darkbros available.

1. Create `client.py` with the following contents and commit it.

   ```python
   def configure_client(factory):
       return factory(verify=False)
   ```

2. Save this training report as `source.sarif`. It models the finding an external scanner would report.

   ```json
   {
     "version": "2.1.0",
     "runs": [{
       "tool": {"driver": {"name": "Darkbros demo"}},
       "invocations": [{"executionSuccessful": true}],
       "results": [{
         "ruleId": "demo/verify-tls",
         "message": {"text": "Certificate verification is explicitly disabled."},
         "locations": [{"physicalLocation": {
           "artifactLocation": {"uri": "client.py"},
           "region": {"startLine": 2}
         }}]
       }]
     }]
   }
   ```

3. Save this as `fix.patch` and apply it with `darkbros --apply-patch fix.patch`. Review the preview and approve it.

   ```diff
   diff --git a/client.py b/client.py
   --- a/client.py
   +++ b/client.py
   @@ -1,2 +1,2 @@
    def configure_client(factory):
   -    return factory(verify=False)
   +    return factory(verify=True)
   ```

4. Save this test as `test_client.py`, then commit the fix and test. Copy the full commit ID from `git rev-parse HEAD`.

   ```python
   from unittest.mock import Mock

   from client import configure_client


   def test_certificate_verification_enabled():
       factory = Mock()
       configure_client(factory)
       factory.assert_called_once_with(verify=True)
   ```

5. Import the report, copy its finding ID, and record the test result. In CI, use the commit under test as `FULL_COMMIT_ID` and keep the XML as a build artifact.

   ```shell
   darkbros --import-audit source.sarif
   python -m pytest test_client.py --junit-xml=retest.xml
   darkbros --link-fix FINDING_ID FULL_COMMIT_ID test_client::test_certificate_verification_enabled
   darkbros --record-retest FINDING_ID retest.xml FULL_COMMIT_ID local
   darkbros --audit-findings
   ```

The record shows a passing test for the configuration change. The mock test checks the setting passed to the client factory. It provides no evidence about a deployed service.
