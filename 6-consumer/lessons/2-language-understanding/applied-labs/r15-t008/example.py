"""Local access-policy evaluation (failure and recovery) for Lesson 2 (R15-T008).

Evaluates allow/deny decisions from a local role/action/resource matrix with
default deny and explicit deny overriding a matching allow, using the Python 3
standard library only.
"""

from __future__ import annotations

from typing import Any, Iterable

REQUIRED_FIELDS = ("role", "action", "resource")

DEFAULT_POLICY: dict[str, dict[str, set[tuple[str, str]]]] = {
    "allow": {
        "reader": {("read", "public")},
        "editor": {("read", "public"), ("write", "public"), ("read", "internal")},
    },
    "deny": {
        # Explicit deny overrides the matching allow for ("read", "internal").
        "editor": {("read", "internal")},
    },
}

DEFAULT_FIXTURE: list[dict[str, Any]] = [
    {"role": "reader", "action": "read", "resource": "public"},
    {"role": "reader", "action": "write", "resource": "public"},
    {"role": "editor", "action": "read", "resource": "internal"},
    {"role": "guest", "action": "read", "resource": "public"},
    {"role": "reader", "action": "", "resource": "public"},
    {"role": "reader", "action": "read", "resource": "public"},
]


def validate_request(request: Any) -> tuple[str, str, str]:
    """Validate that request is a dict with non-empty string role, action, resource."""
    if not isinstance(request, dict):
        raise ValueError(
            f"Request must be a dict, got {type(request).__name__}: {request!r}"
        )

    cleaned: list[str] = []
    for field in REQUIRED_FIELDS:
        if field not in request:
            raise ValueError(f"Missing required field: '{field}'")
        value = request[field]
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError(
                f"Field '{field}' must be a non-empty string, got {value!r}"
            )
        cleaned.append(value.strip().lower())

    return cleaned[0], cleaned[1], cleaned[2]


def evaluate_request(
    request: Any,
    policy: dict[str, dict[str, set[tuple[str, str]]]] = DEFAULT_POLICY,
) -> dict[str, str]:
    """Evaluate a single access request with default deny and deny-over-allow."""
    role, action, resource = validate_request(request)
    pair = (action, resource)

    allow_map = policy.get("allow", {})
    deny_map = policy.get("deny", {})

    # Explicit deny always takes precedence over any matching allow.
    if pair in deny_map.get(role, set()):
        return {"decision": "deny", "reason": "explicit_deny"}

    if pair in allow_map.get(role, set()):
        return {"decision": "allow", "reason": "explicit_allow"}

    if role not in allow_map and role not in deny_map:
        return {"decision": "deny", "reason": "unknown_role_default_deny"}

    return {"decision": "deny", "reason": "default_deny"}


def process_requests(
    requests: Iterable[Any],
    policy: dict[str, dict[str, set[tuple[str, str]]]] = DEFAULT_POLICY,
) -> list[dict[str, Any]]:
    """Evaluate a sequence of requests, catching invalid inputs without losing state."""
    results: list[dict[str, Any]] = []
    for request in requests:
        try:
            outcome = evaluate_request(request, policy=policy)
            results.append(
                {
                    "status": "ok",
                    "decision": outcome["decision"],
                    "reason": outcome["reason"],
                    "request": request,
                }
            )
        except ValueError as exc:
            results.append(
                {
                    "status": "error",
                    "error": str(exc),
                    "request": request,
                }
            )
    return results


def main() -> int:
    """Run DEFAULT_FIXTURE showing normal, deny-override, invalid, and recovery."""
    results = process_requests(DEFAULT_FIXTURE)
    for index, item in enumerate(results, start=1):
        if item["status"] == "ok":
            print(
                f"{index}. {item['request']} -> "
                f"decision={item['decision']} ({item['reason']})"
            )
        else:
            print(f"{index}. {item['request']} -> error: {item['error']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
