# R15-T008: Explicit Access-Policy Evaluation (Failure and Recovery)

This applied lab extends [Understand language](../../README.md) with a local-only role/action/resource access-policy evaluator implemented using the Python 3 standard library.

## Purpose and lesson connection

- **Lesson context**: Lesson 2 introduces extracting structured intents and entities from user requests and securing an HTTP endpoint (`authlevel` / function keys).
- **Access-policy evaluation**: Models the next step—deciding whether an identified `role` is allowed to perform an `action` on a `resource` before executing a command:
  - `reader` may `read` `public` (`allow`).
  - `reader` cannot `write` (`deny`, default deny).
  - Explicit `deny` overrides a matching `allow` (`editor` reading `internal` → `deny`).
  - Unknown roles (such as `guest`) are denied by default.
- **Failure and recovery**: Request 5 has an empty `action` (`""`), which raises a `ValueError` that `process_requests` reports clearly without crashing or corrupting the policy state; Request 6 (`reader` reading `public`) immediately succeeds (`allow`).

## Scope and limitations

- **Simulated / local-only**: Uses an in-memory Python dictionary policy matrix and local fixtures with the Python 3 standard library only.
- **No external services**: Does not use LUIS, Azure Functions, cloud IAM/RBAC, or physical smart-timer hardware.

## Exact invocation and expected output

Run from the repository root with Python 3:

```bash
python3 6-consumer/lessons/2-language-understanding/applied-labs/r15-t008/example.py
```

Expected output:

```text
1. {'role': 'reader', 'action': 'read', 'resource': 'public'} -> decision=allow (explicit_allow)
2. {'role': 'reader', 'action': 'write', 'resource': 'public'} -> decision=deny (default_deny)
3. {'role': 'editor', 'action': 'read', 'resource': 'internal'} -> decision=deny (explicit_deny)
4. {'role': 'guest', 'action': 'read', 'resource': 'public'} -> decision=deny (unknown_role_default_deny)
5. {'role': 'reader', 'action': '', 'resource': 'public'} -> error: Field 'action' must be a non-empty string, got ''
6. {'role': 'reader', 'action': 'read', 'resource': 'public'} -> decision=allow (explicit_allow)
```

## Run unit tests

```bash
python3 -m unittest discover -s 6-consumer/lessons/2-language-understanding/applied-labs/r15-t008 -p "test_*.py"
```
