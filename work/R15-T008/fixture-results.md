# R15-T008 Fixture Results

- **Tool versions**:
  - `python3 --version`: `Python 3.14.8`
  - `git --version`: `git version 2.54.0 (Apple Git-157)`
- **Command**:
  ```bash
  python3 6-consumer/lessons/2-language-understanding/applied-labs/r15-t008/example.py
  ```
- **Exact fixture inputs**:
  1. `{"role": "reader", "action": "read", "resource": "public"}`
  2. `{"role": "reader", "action": "write", "resource": "public"}`
  3. `{"role": "editor", "action": "read", "resource": "internal"}`
  4. `{"role": "guest", "action": "read", "resource": "public"}`
  5. `{"role": "reader", "action": "", "resource": "public"}`
  6. `{"role": "reader", "action": "read", "resource": "public"}`
- **Expected vs. actual** (exit code `0`):
  1. `reader` reading `public` -> expected `allow (explicit_allow)`, actual `allow (explicit_allow)`
  2. `reader` writing `public` -> expected `deny (default_deny)`, actual `deny (default_deny)`
  3. `editor` reading `internal` -> expected `deny (explicit_deny)`, actual `deny (explicit_deny)`
  4. `guest` reading `public` -> expected `deny (unknown_role_default_deny)`, actual `deny (unknown_role_default_deny)`
  5. `reader` with empty `action` -> expected `error`, actual `error: Field 'action' must be a non-empty string, got ''`
  6. `reader` reading `public` (recovery) -> expected `allow (explicit_allow)`, actual `allow (explicit_allow)`
- **Actual output**:
  ```text
  1. {'role': 'reader', 'action': 'read', 'resource': 'public'} -> decision=allow (explicit_allow)
  2. {'role': 'reader', 'action': 'write', 'resource': 'public'} -> decision=deny (default_deny)
  3. {'role': 'editor', 'action': 'read', 'resource': 'internal'} -> decision=deny (explicit_deny)
  4. {'role': 'guest', 'action': 'read', 'resource': 'public'} -> decision=deny (unknown_role_default_deny)
  5. {'role': 'reader', 'action': '', 'resource': 'public'} -> error: Field 'action' must be a non-empty string, got ''
  6. {'role': 'reader', 'action': 'read', 'resource': 'public'} -> decision=allow (explicit_allow)
  ```
