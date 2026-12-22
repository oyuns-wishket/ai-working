import base64
import importlib.util
import json
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "cliproxy_accounts.py"
spec = importlib.util.spec_from_file_location("cliproxy_accounts", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class MatchTest(unittest.TestCase):
    files = [
        {"name": "claude-a@example.com.json", "email": "a@example.com", "provider": "claude"},
        {"name": "codex-1-a@example.com-team.json", "email": "a@example.com", "provider": "codex"},
        {"name": "claude-b@example.com.json", "email": "b@example.com", "provider": "claude"},
    ]

    def test_email_matches_every_provider(self):
        self.assertEqual(len(mod.match(self.files, "A@example.com", None)), 2)

    def test_provider_filter(self):
        hits = mod.match(self.files, "a@example.com", "codex")
        self.assertEqual([h["provider"] for h in hits], ["codex"])

    def test_file_name_match(self):
        self.assertEqual(len(mod.match(self.files, "claude-b@example.com.json", None)), 1)

    def test_no_partial_match(self):
        self.assertEqual(mod.match(self.files, "example.com", None), [])


class JwtTest(unittest.TestCase):
    def test_email_from_unsigned_payload(self):
        payload = base64.urlsafe_b64encode(json.dumps({"email": "x@example.com"}).encode()).decode().rstrip("=")
        self.assertEqual(mod.jwt_email(f"h.{payload}.s"), "x@example.com")

    def test_garbage_returns_empty(self):
        self.assertEqual(mod.jwt_email("not-a-jwt"), "")


if __name__ == "__main__":
    unittest.main()
