"""Unit tests for the R15-T006 security-scenario rubric example."""

from __future__ import annotations

import contextlib
import importlib.util
import io
from pathlib import Path
import unittest

_MODULE_PATH = Path(__file__).with_name("example.py")
_SPEC = importlib.util.spec_from_file_location("r15_t006_example", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
example = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(example)


class SecurityScenarioRubricTests(unittest.TestCase):
    """Verify structural rubric rules, threat-control mapping, and refactor equivalence."""

    def test_complete_consistent_scenario_passes(self) -> None:
        result = example.evaluate_scenario(example.DEFAULT_SCENARIOS[0])
        self.assertEqual(result, {"status": "pass", "reasons": []})

    def test_missing_asset_scenario_fails(self) -> None:
        result = example.evaluate_scenario(example.DEFAULT_SCENARIOS[1])
        self.assertEqual(
            result, {"status": "fail", "reasons": ["missing_or_empty:asset"]}
        )

        omitted_asset = {
            "threat": "Unauthorized access to the local prediction endpoint",
            "control": "Restrict endpoint access with internal firewall rules",
            "residual_risk": "Compromised internal host remains a risk",
        }
        self.assertEqual(
            example.evaluate_scenario(omitted_asset),
            {"status": "fail", "reasons": ["missing_or_empty:asset"]},
        )

    def test_missing_other_required_fields_fail(self) -> None:
        scenario = {
            "asset": "IoT Edge container",
            "threat": "",
            "control": "Use TLS on internal network",
            "residual_risk": "   ",
        }
        result = example.evaluate_scenario(scenario)
        self.assertEqual(
            result,
            {
                "status": "fail",
                "reasons": ["missing_or_empty:threat", "missing_or_empty:residual_risk"],
            },
        )

    def test_unrelated_control_flagged_for_human_review(self) -> None:
        result = example.evaluate_scenario(example.DEFAULT_SCENARIOS[2])
        self.assertEqual(
            result,
            {
                "status": "needs_human_review",
                "reasons": ["control_unrelated_to_threat"],
            },
        )

        reboot_control = {
            "asset": "IoT Edge container",
            "threat": "Network sniffing of local prediction traffic",
            "control": "Reboot the edge camera every Monday",
            "residual_risk": "Traffic remains unencrypted",
        }
        self.assertEqual(
            example.evaluate_scenario(reboot_control),
            {
                "status": "needs_human_review",
                "reasons": ["control_unrelated_to_threat"],
            },
        )

    def test_non_dict_scenario_raises_value_error(self) -> None:
        for invalid in ("not-a-dict", ["asset"], None, 123):
            with self.subTest(scenario=invalid):
                with self.assertRaises(ValueError):
                    example.evaluate_scenario(invalid)  # type: ignore[arg-type]

    def test_baseline_and_refactored_equivalence_across_cases(self) -> None:
        cases = [
            *example.DEFAULT_SCENARIOS,
            {
                "asset": "IoT Edge device camera feed",
                "threat": "Unencrypted local network traffic exposing fruit images",
                "control": "Enable TLS encryption for all local prediction requests",
                "residual_risk": "Compromised endpoint keys require rotation",
            },
            {
                "asset": "Local IoT Edge fruit-detector prediction endpoint",
                "threat": "Unauthorized endpoint access and unencrypted traffic on local network",
                "control": "Restrict endpoint with firewall rules and enable TLS encryption",
                "residual_risk": "Compromised host on VLAN remains a risk",
            },
            {
                "asset": "Local IoT Edge fruit-detector endpoint",
                "threat": "Unauthorized endpoint access and unencrypted network traffic",
                "control": "Restrict endpoint access with firewall rules",
                "residual_risk": "Network traffic could still be intercepted",
            },
            {
                "asset": "IoT Edge device camera feed",
                "threat": "Unencrypted local network traffic exposing fruit images",
                "control": "Review system details and audit logs weekly",
                "residual_risk": "Traffic remains unencrypted",
            },
            {
                "asset": "IoT Edge device",
                "threat": "Physical theft of factory floor enclosure",
                "control": "Lock the server rack cabinet",
                "residual_risk": "Insider key access remains",
            },
        ]
        for index, scenario in enumerate(cases):
            with self.subTest(case_index=index):
                self.assertEqual(
                    example.evaluate_scenario_baseline(scenario),
                    example.evaluate_scenario(scenario),
                )

    def test_no_matching_threat_category_needs_human_review(self) -> None:
        scenario = {
            "asset": "IoT Edge device",
            "threat": "Physical theft of factory floor enclosure",
            "control": "Lock the server rack cabinet",
            "residual_risk": "Insider key access remains",
        }
        self.assertEqual(
            example.evaluate_scenario(scenario),
            {
                "status": "needs_human_review",
                "reasons": ["control_unrelated_to_threat"],
            },
        )

    def test_partial_word_substring_does_not_match(self) -> None:
        scenario = {
            "asset": "IoT Edge device camera feed",
            "threat": "Unencrypted local network traffic exposing fruit images",
            "control": "Review system details and audit logs weekly",
            "residual_risk": "Traffic remains unencrypted",
        }
        # 'details' contains 'tls' as a substring, but not as a whole word.
        self.assertEqual(
            example.evaluate_scenario(scenario),
            {
                "status": "needs_human_review",
                "reasons": ["control_unrelated_to_threat"],
            },
        )

    def test_control_from_different_threat_category_flagged(self) -> None:
        scenario = {
            "asset": "IoT Edge device camera feed",
            "threat": "Unencrypted local network traffic exposing fruit images",
            "control": "Verify signed container image digest before deployment",
            "residual_risk": "Network eavesdropping remains unmitigated",
        }
        self.assertEqual(
            example.evaluate_scenario(scenario),
            {
                "status": "needs_human_review",
                "reasons": ["control_unrelated_to_threat"],
            },
        )

    def test_valid_threat_control_pair_passes(self) -> None:
        scenario = {
            "asset": "IoT Edge device camera feed",
            "threat": "Unencrypted local network traffic exposing fruit images",
            "control": "Enable TLS encryption for all local prediction requests",
            "residual_risk": "Compromised endpoint keys require rotation",
        }
        self.assertEqual(
            example.evaluate_scenario(scenario),
            {"status": "pass", "reasons": []},
        )

    def test_multiple_threat_categories_with_aligned_controls_pass(self) -> None:
        scenario = {
            "asset": "Local IoT Edge fruit-detector prediction endpoint",
            "threat": "Unauthorized endpoint access and unencrypted traffic on local network",
            "control": "Restrict endpoint with firewall rules and enable TLS encryption",
            "residual_risk": "Compromised host on VLAN remains a risk",
        }
        self.assertEqual(
            example.evaluate_scenario(scenario),
            {"status": "pass", "reasons": []},
        )

    def test_multiple_threats_with_only_one_aligned_control_need_review(self) -> None:
        scenario = {
            "asset": "Local IoT Edge fruit-detector endpoint",
            "threat": "Unauthorized endpoint access and unencrypted network traffic",
            "control": "Restrict endpoint access with firewall rules",
            "residual_risk": "Network traffic could still be intercepted",
        }
        self.assertEqual(
            example.evaluate_scenario(scenario),
            {
                "status": "needs_human_review",
                "reasons": ["control_unrelated_to_threat"],
            },
        )

    def test_main_cli_output(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            exit_code = example.main()
        self.assertEqual(exit_code, 0)
        self.assertEqual(
            stdout.getvalue(),
            "complete_consistent_scenario: status=pass | reasons=[]\n"
            "missing_asset_scenario: status=fail | reasons=['missing_or_empty:asset']\n"
            "unrelated_control_scenario: status=needs_human_review | reasons=['control_unrelated_to_threat']\n"
            "Baseline and refactored outputs match: True\n",
        )


if __name__ == "__main__":
    unittest.main()
