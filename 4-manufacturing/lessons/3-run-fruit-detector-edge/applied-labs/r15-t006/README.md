# R15-T006: Security-Scenario Rubric (Refactored Teaching Example)

This applied lab extends [Run your fruit detector on the edge](../../README.md) with a local-only security-scenario rubric checker implemented using the Python 3 standard library.

## How it connects to the lesson

- **Edge security context**: Evaluates three fictional scenarios tied to running a Custom Vision fruit detector in an IoT Edge container on a local network (`asset`, `threat`, `control`, `residual_risk`).
- **Structural rubric**:
  - A complete, consistent scenario returns `pass`.
  - A scenario missing `asset` (or any required field) returns `fail`.
  - A scenario whose `control` is unrelated to the stated `threat` returns `needs_human_review`.
- **Threat-to-control alignment mapping**: Uses whole-word keyword matching against `THREAT_CONTROL_CATEGORIES`, checking all matching threat categories (for example, `network_eavesdropping` expects encryption/transport controls such as `tls` or `https`, so unrelated actions like painting a conveyor belt or rebooting a camera are flagged for human review). This is only a basic structural heuristic—a matching keyword does **not** prove that a control genuinely mitigates a threat.
- **Refactor equivalence**: Keeps `evaluate_scenario_baseline()` intact and extracts `check_threat_control_alignment()` into `evaluate_scenario()`, verifying identical outputs on the fixture.

## Scope and limitations

- **Simulated / local-only**: Evaluates fictional in-memory dictionaries with no Azure IoT Edge runtime, Docker containers, Custom Vision models, or physical hardware.
- **Human review required**: Automated checks only verify the structural rubric and basic whole-word keyword heuristic; they **cannot** judge the actual quality or soundness of human security explanations.

## Exact invocation and expected output

Run from the repository root with Python 3:

```bash
python3 4-manufacturing/lessons/3-run-fruit-detector-edge/applied-labs/r15-t006/example.py
```

Expected output:

```text
complete_consistent_scenario: status=pass | reasons=[]
missing_asset_scenario: status=fail | reasons=['missing_or_empty:asset']
unrelated_control_scenario: status=needs_human_review | reasons=['control_unrelated_to_threat']
Baseline and refactored outputs match: True
```

## Run unit tests

The unit test suite contains 12 tests. Run them from the repository root:

```bash
python3 -m unittest discover -s 4-manufacturing/lessons/3-run-fruit-detector-edge/applied-labs/r15-t006 -p "test_*.py"
```
