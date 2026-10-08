from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "setup.py"
SPEC = importlib.util.spec_from_file_location("google_workspace_setup", SCRIPT)
setup = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = setup
SPEC.loader.exec_module(setup)


class ScopeSelectionTests(unittest.TestCase):
    def test_drive_only_resolves_to_exactly_the_drive_scope(self):
        self.assertEqual(
            setup.scopes_for_services("drive"),
            ["https://www.googleapis.com/auth/drive.file"],
        )

    def test_invalid_service_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsupported Google service"):
            setup.scopes_for_services("drive,mailbox")

    def test_cli_rejects_unknown_service_before_starting_oauth(self):
        for auth_mode in ("--auth-url", "--auth-local"):
            with self.subTest(auth_mode=auth_mode):
                with patch.object(sys, "argv", [str(SCRIPT), auth_mode, "--services", "mailbox"]):
                    with contextlib.redirect_stderr(io.StringIO()):
                        with self.assertRaises(SystemExit) as exc:
                            setup.main()
                self.assertEqual(exc.exception.code, 2)

    def test_callback_scope_cannot_exceed_requested_scopes(self):
        with self.assertRaisesRegex(ValueError, "not requested"):
            setup.validate_granted_scopes(
                ["https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/gmail.send"],
                ["https://www.googleapis.com/auth/drive.file"],
            )

    def test_default_scope_set_is_preserved(self):
        self.assertEqual(setup.scopes_for_services(), list(setup.SCOPES))
        self.assertEqual(setup.scopes_for_services("all"), list(setup.SCOPES))

    def test_local_callback_stores_drive_only_token_without_printing_secrets(self):
        captured = {}
        drive_scope = "https://www.googleapis.com/auth/drive.file"

        class FakeCredentials:
            granted_scopes = [drive_scope]

            def to_json(self):
                return __import__("json").dumps({
                    "token": "NOT_A_REAL_ACCESS_VALUE",
                    "refresh_token": "NOT_A_REAL_REFRESH_VALUE",
                    "client_id": "test-client",
                    "scopes": [drive_scope],
                })

        class FakeInstalledFlow:
            @classmethod
            def from_client_secrets_file(cls, path, *, scopes, **kwargs):
                captured["path"] = path
                captured["scopes"] = list(scopes)
                captured["kwargs"] = kwargs
                return cls()

            def run_local_server(self, **kwargs):
                captured["local_server"] = kwargs
                return FakeCredentials()

        flow_package = types.ModuleType("google_auth_oauthlib")
        flow_module = types.ModuleType("google_auth_oauthlib.flow")
        flow_module.InstalledAppFlow = FakeInstalledFlow
        flow_package.flow = flow_module

        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            client_secret = temp / "client.json"
            token_path = temp / "google_token.json"
            client_secret.write_text("{}", encoding="utf-8")
            output = io.StringIO()
            with patch.object(setup, "CLIENT_SECRET_PATH", client_secret), \
                 patch.object(setup, "TOKEN_PATH", token_path), \
                 patch.object(setup, "_ensure_deps"), \
                 patch.dict(sys.modules, {
                     "google_auth_oauthlib": flow_package,
                     "google_auth_oauthlib.flow": flow_module,
                 }), \
                 contextlib.redirect_stdout(output):
                setup.authorize_locally("drive")

            saved = __import__("json").loads(token_path.read_text(encoding="utf-8"))
            self.assertEqual(captured["scopes"], [drive_scope])
            self.assertEqual(captured["local_server"]["host"], "localhost")
            self.assertEqual(captured["local_server"]["bind_addr"], "127.0.0.1")
            self.assertEqual(captured["local_server"]["port"], 0)
            self.assertTrue(captured["local_server"]["open_browser"])
            self.assertEqual(saved["scopes"], [drive_scope])
            self.assertNotIn("NOT_A_REAL_ACCESS_VALUE", output.getvalue())
            self.assertNotIn("NOT_A_REAL_REFRESH_VALUE", output.getvalue())

    def test_auth_url_passes_only_selected_scopes_to_oauth_flow(self):
        captured = {}

        class FakeFlow:
            code_verifier = "test-verifier-not-a-credential"

            @classmethod
            def from_client_secrets_file(cls, path, *, scopes, redirect_uri, autogenerate_code_verifier):
                captured["path"] = path
                captured["scopes"] = list(scopes)
                captured["redirect_uri"] = redirect_uri
                captured["autogenerate_code_verifier"] = autogenerate_code_verifier
                return cls()

            def authorization_url(self, **kwargs):
                captured["authorization_options"] = kwargs
                return "https://example.invalid/oauth", "test-state"

        flow_package = types.ModuleType("google_auth_oauthlib")
        flow_module = types.ModuleType("google_auth_oauthlib.flow")
        flow_module.Flow = FakeFlow
        flow_package.flow = flow_module

        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            client_secret = temp / "client.json"
            client_secret.write_text("{}", encoding="utf-8")
            pending_auth = temp / "pending.json"
            output = io.StringIO()
            with patch.object(setup, "CLIENT_SECRET_PATH", client_secret), \
                 patch.object(setup, "PENDING_AUTH_PATH", pending_auth), \
                 patch.object(setup, "_ensure_deps"), \
                 patch.dict(sys.modules, {
                     "google_auth_oauthlib": flow_package,
                     "google_auth_oauthlib.flow": flow_module,
                 }), \
                 contextlib.redirect_stdout(output):
                setup.get_auth_url("drive")

            self.assertEqual(captured["scopes"], ["https://www.googleapis.com/auth/drive.file"])
            self.assertEqual(captured["redirect_uri"], setup.REDIRECT_URI)
            self.assertIn("https://example.invalid/oauth", output.getvalue())
            pending = __import__("json").loads(pending_auth.read_text(encoding="utf-8"))
            self.assertEqual(pending["scopes"], ["https://www.googleapis.com/auth/drive.file"])


if __name__ == "__main__":
    unittest.main()
