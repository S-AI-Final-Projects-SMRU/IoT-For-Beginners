"""Local security-scenario rubric example for Lesson 3 (R15-T006).

Evaluates fictional IoT Edge fruit-detector security scenarios with asset,
threat, control, and residual_risk fields using the Python 3 standard library.
Automated checks only verify structural completeness and a basic whole-word
threat-to-control heuristic; human review is required to judge explanation quality.
"""

from __future__ import annotations

import re
from typing import Any

REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")

# Explicit threat-to-control alignment mapping for the edge fruit-detector lesson.
# Each entry maps a threat category to:
#   (threat_keywords, aligned_control_keywords)
# Unrelated controls (e.g., painting a conveyor belt or rebooting a camera) do
# not match the aligned control keywords and are flagged for human review.
THREAT_CONTROL_CATEGORIES: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "unauthorized_endpoint_access": (
        ("unauthorized", "endpoint", "api", "access"),
        ("firewall", "vlan", "mtls", "auth", "allowlist", "restrict"),
    ),
    "network_eavesdropping": (
        ("eavesdropping", "sniffing", "unencrypted", "traffic", "intercept"),
        ("tls", "https", "encrypt", "vpn", "mtls"),
    ),
    "container_tampering": (
        ("tamper", "container", "image", "module", "rogue"),
        ("signed", "digest", "verify", "readonly", "registry"),
    ),
}

DEFAULT_SCENARIOS: list[dict[str, str]] = [
    {
        "name": "complete_consistent_scenario",
        "asset": "Local IoT Edge fruit-detector prediction endpoint",
        "threat": "Unauthorized access to the local prediction endpoint without an API key",
        "control": "Restrict endpoint access to the internal VLAN with firewall rules and mTLS",
        "residual_risk": "A compromised host inside the VLAN could still reach the endpoint; requires host hardening",
    },
    {
        "name": "missing_asset_scenario",
        "asset": "",
        "threat": "Unauthorized access to the local prediction endpoint",
        "control": "Restrict endpoint access with internal firewall rules",
        "residual_risk": "Unpatched hosts on the same subnet remain a risk",
    },
    {
        "name": "unrelated_control_scenario",
        "asset": "IoT Edge device camera feed",
        "threat": "Unencrypted local network traffic exposing fruit-detector images",
        "control": "Paint the factory conveyor belt blue for visual contrast",
        "residual_risk": "Network eavesdropping on local image traffic remains unmitigated",
    },
]


def validate_scenario_input(scenario: Any) -> dict[str, Any]:
    """Ensure the scenario input is a dictionary."""
    if not isinstance(scenario, dict):
        raise ValueError(
            f"Scenario must be a dict, got {type(scenario).__name__}: {scenario!r}"
        )
    return scenario


def _contains_whole_word(text: str, words: tuple[str, ...]) -> bool:
    """Return True if any keyword appears as a whole word in text."""
    tokens = set(re.findall(r"[a-z0-9]+", text.lower()))
    return any(word in tokens for word in words)


def check_threat_control_alignment(threat: str, control: str) -> bool:
    """Return True only if every matched threat category has an aligned control."""
    matched_control_sets = [
        control_keywords
        for threat_keywords, control_keywords in THREAT_CONTROL_CATEGORIES.values()
        if _contains_whole_word(threat, threat_keywords)
    ]

    return bool(matched_control_sets) and all(
        _contains_whole_word(control, control_keywords)
        for control_keywords in matched_control_sets
    )


def evaluate_scenario_baseline(scenario: dict[str, Any]) -> dict[str, Any]:
    """Independent baseline rubric evaluator (before extracting alignment helper)."""
    record = validate_scenario_input(scenario)
    missing_or_empty: list[str] = []

    for field in REQUIRED_FIELDS:
        value = record.get(field)
        if not isinstance(value, str) or value.strip() == "":
            missing_or_empty.append(field)

    if missing_or_empty:
        return {
            "status": "fail",
            "reasons": [f"missing_or_empty:{field}" for field in missing_or_empty],
        }

    threat_tokens = set(re.findall(r"[a-z0-9]+", record["threat"].lower()))
    control_tokens = set(re.findall(r"[a-z0-9]+", record["control"].lower()))
    matched_control_sets = [
        control_keywords
        for threat_keywords, control_keywords in THREAT_CONTROL_CATEGORIES.values()
        if any(keyword in threat_tokens for keyword in threat_keywords)
    ]
    aligned = bool(matched_control_sets) and all(
        any(keyword in control_tokens for keyword in control_keywords)
        for control_keywords in matched_control_sets
    )

    if not aligned:
        return {
            "status": "needs_human_review",
            "reasons": ["control_unrelated_to_threat"],
        }

    return {"status": "pass", "reasons": []}


def evaluate_scenario(scenario: dict[str, Any]) -> dict[str, Any]:
    """Refactored rubric evaluator delegating threat-control alignment check."""
    record = validate_scenario_input(scenario)
    missing_or_empty: list[str] = []

    for field in REQUIRED_FIELDS:
        value = record.get(field)
        if not isinstance(value, str) or value.strip() == "":
            missing_or_empty.append(field)

    if missing_or_empty:
        return {
            "status": "fail",
            "reasons": [f"missing_or_empty:{field}" for field in missing_or_empty],
        }

    if not check_threat_control_alignment(record["threat"], record["control"]):
        return {
            "status": "needs_human_review",
            "reasons": ["control_unrelated_to_threat"],
        }

    return {"status": "pass", "reasons": []}


def main() -> int:
    """Evaluate DEFAULT_SCENARIOS with baseline and refactored evaluators."""
    baseline_results = [evaluate_scenario_baseline(item) for item in DEFAULT_SCENARIOS]
    refactored_results = [evaluate_scenario(item) for item in DEFAULT_SCENARIOS]
    equivalent = baseline_results == refactored_results

    for scenario, result in zip(DEFAULT_SCENARIOS, refactored_results):
        print(
            f"{scenario['name']}: status={result['status']} | "
            f"reasons={result['reasons']}"
        )
    print(f"Baseline and refactored outputs match: {equivalent}")
    return 0 if equivalent else 1


if __name__ == "__main__":
    raise SystemExit(main())
