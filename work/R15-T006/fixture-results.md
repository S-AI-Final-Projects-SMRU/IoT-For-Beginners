# R15-T006 Fixture Results

- **Python version**: `Python 3.14.8` (`python3 --version`)
- **Command**:
  ```bash
  python3 4-manufacturing/lessons/3-run-fruit-detector-edge/applied-labs/r15-t006/example.py
  ```

### Exact fixture inputs

```python
[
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
```

- **Expected vs. actual**:
  - `complete_consistent_scenario`: expected `status=pass | reasons=[]`, actual `status=pass | reasons=[]`
  - `missing_asset_scenario`: expected `status=fail | reasons=['missing_or_empty:asset']`, actual `status=fail | reasons=['missing_or_empty:asset']`
  - `unrelated_control_scenario`: expected `status=needs_human_review | reasons=['control_unrelated_to_threat']`, actual `status=needs_human_review | reasons=['control_unrelated_to_threat']`
  - `Baseline and refactored outputs match: True`
- **Actual output** (exit code `0`):
  ```text
  complete_consistent_scenario: status=pass | reasons=[]
  missing_asset_scenario: status=fail | reasons=['missing_or_empty:asset']
  unrelated_control_scenario: status=needs_human_review | reasons=['control_unrelated_to_threat']
  Baseline and refactored outputs match: True
  ```
