# Netutils Unit Test Report

## Command run (from /workspace)

```
PYTHONDONTWRITEBYTECODE=1 python -m pytest tests/unit -p no:cacheprovider
```

## Summary line (exact)

```
============= 4 failed, 880 passed, 2 skipped, 6 xfailed in 6.65s ==============
```

| Outcome | Count |
|---|---|
| passed | 880 |
| failed | 4 |
| errors | 0 |
| skipped | 2 |
| xfailed | 6 |

## Failed / errored tests

| # | Test ID | Label |
|---|---|---|
| 1 | `tests/unit/test_dns.py::test_is_fqdn_resolvable[data0]` | environment |
| 2 | `tests/unit/test_dns.py::test_is_fqdn_resolvable[data1]` | environment |
| 3 | `tests/unit/test_dns.py::test_fqdn_to_ip[data0]` | environment |
| 4 | `tests/unit/test_dns.py::test_fqdn_to_ip[data1]` | environment |

No errored tests.

### 1–2. `test_is_fqdn_resolvable[data0]` (google.com), `test_is_fqdn_resolvable[data1]` (yahoo.com)

- **Cause:** `AssertionError: assert False == True`, raised at `tests/unit/test_dns.py:23`.
  `dns.is_fqdn_resolvable('google.com')` / `('yahoo.com')` returned `False`.
- **Why environment:** `netutils/dns.py` lines 52–56 call `socket.getaddrinfo(hostname, 0)`
  and return `False` on any `socket.error`. The traceback does not show the
  swallowed exception. The read-only check below shows that `getaddrinfo` fails in this
  sandbox with `[Errno -3] Temporary failure in name resolution`. That's the sandbox
  blocking DNS, not a wrong value computed by the code.
- **Label:** environment
- **Confirm:** On a machine with normal DNS, run:
  ```
  python -m pytest 'tests/unit/test_dns.py::test_is_fqdn_resolvable[data0]' 'tests/unit/test_dns.py::test_is_fqdn_resolvable[data1]'
  ```

### 3–4. `test_fqdn_to_ip[data0]` (google.com), `test_fqdn_to_ip[data1]` (yahoo.com)

- **Cause:** `socket.gaierror: [Errno -3] Temporary failure in name resolution`, raised at
  `/usr/local/lib/python3.12/socket.py:978` (`_socket.getaddrinfo`), called from
  `netutils/dns.py:29` (`fqdn_to_ip`), called from `tests/unit/test_dns.py:28`.
- **Why environment:** The traceback shows a DNS lookup failure. The sandbox blocked the lookup.
- **Label:** environment
- **Confirm:** On a machine with normal DNS, run:
  ```
  python -m pytest 'tests/unit/test_dns.py::test_fqdn_to_ip[data0]' 'tests/unit/test_dns.py::test_fqdn_to_ip[data1]'
  ```

## Supporting read-only check

Command (in this sandbox, from /workspace):
```
python -c "import socket; print(socket.getaddrinfo('google.com',0))"
```
Output (last line):
```
socket.gaierror: [Errno -3] Temporary failure in name resolution
```

## Notes

- The 6 xfailed tests are marked as known bugs in `tests/unit/test_vlan.py`. They are
  expected failures, not failures in this run.
- `git status --short` after the run showed only ` D agent/reports/test-summary.md`, which
  was there before the run. The test run changed no other files.
