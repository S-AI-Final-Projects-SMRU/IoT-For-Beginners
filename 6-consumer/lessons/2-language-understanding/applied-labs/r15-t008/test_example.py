"""Unit tests for the R15-T008 access-policy evaluation example."""

from __future__ import annotations

import contextlib
import importlib.util
import io
from pathlib import Path
import unittest

_MODULE_PATH = Path(__file__).with_name("example.py")
_SPEC = importlib.util.spec_from_file_location("r15_t008_example", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
example = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(example)


class AccessPolicyEvaluationTests(unittest.TestCase):
    """Verify allow/deny rules, precedence, invalid input, and recovery."""

    def test_reader_may_read_public(self) -> None:
        result = example.evaluate_request(
            {"role": "reader", "action": "read", "resource": "public"}
        )
        self.assertEqual(result, {"decision": "allow", "reason": "explicit_allow"})

    def test_reader_cannot_write(self) -> None:
        result = example.evaluate_request(
            {"role": "reader", "action": "write", "resource": "public"}
        )
        self.assertEqual(result, {"decision": "deny", "reason": "default_deny"})

    def test_explicit_deny_overrides_matching_allow(self) -> None:
        result = example.evaluate_request(
            {"role": "editor", "action": "read", "resource": "internal"}
        )
        self.assertEqual(result, {"decision": "deny", "reason": "explicit_deny"})

    def test_unknown_role_is_denied(self) -> None:
        result = example.evaluate_request(
            {"role": "guest", "action": "read", "resource": "public"}
        )
        self.assertEqual(
            result, {"decision": "deny", "reason": "unknown_role_default_deny"}
        )

    def test_default_deny_for_unmatched_resource_or_action(self) -> None:
        result = example.evaluate_request(
            {"role": "editor", "action": "delete", "resource": "public"}
        )
        self.assertEqual(result, {"decision": "deny", "reason": "default_deny"})

    def test_invalid_and_missing_data_raise_value_error(self) -> None:
        invalid_cases = [
            "not-a-dict",
            {"role": "reader", "action": "read"},
            {"role": "reader", "action": "", "resource": "public"},
            {"role": "   ", "action": "read", "resource": "public"},
            {"role": "reader", "action": "read", "resource": 123},
        ]
        for bad_request in invalid_cases:
            with self.subTest(request=bad_request):
                with self.assertRaises(ValueError):
                    example.evaluate_request(bad_request)

    def test_invalid_request_followed_by_valid_recovery(self) -> None:
        requests = [
            {"role": "reader", "action": "", "resource": "public"},
            {"role": "reader", "action": "read", "resource": "public"},
        ]
        results = example.process_requests(requests)
        self.assertEqual(results[0]["status"], "error")
        self.assertIn("action", results[0]["error"])
        self.assertEqual(results[1]["status"], "ok")
        self.assertEqual(results[1]["decision"], "allow")
        self.assertEqual(results[1]["reason"], "explicit_allow")

    def test_main_cli_output(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            exit_code = example.main()
        self.assertEqual(exit_code, 0)
        self.assertEqual(
            stdout.getvalue(),
            "1. {'role': 'reader', 'action': 'read', 'resource': 'public'} -> decision=allow (explicit_allow)\n"
            "2. {'role': 'reader', 'action': 'write', 'resource': 'public'} -> decision=deny (default_deny)\n"
            "3. {'role': 'editor', 'action': 'read', 'resource': 'internal'} -> decision=deny (explicit_deny)\n"
            "4. {'role': 'guest', 'action': 'read', 'resource': 'public'} -> decision=deny (unknown_role_default_deny)\n"
            "5. {'role': 'reader', 'action': '', 'resource': 'public'} -> error: Field 'action' must be a non-empty string, got ''\n"
            "6. {'role': 'reader', 'action': 'read', 'resource': 'public'} -> decision=allow (explicit_allow)\n",
        )


if __name__ == "__main__":
    unittest.main()
