# Netutils Unit Test Report

## Command run

From `/workspace`:

```
PYTHONDONTWRITEBYTECODE=1 python -m pytest tests/unit -p no:cacheprovider
```

## Summary line (exactly as printed)

```
============= 4 failed, 880 passed, 2 skipped, 6 xfailed in 10.51s =============
```

| Outcome  | Count |
|----------|-------|
| passed   | 880   |
| failed   | 4     |
| errors   | 0     |
| skipped  | 2     |
| xfailed  | 6     |

## Failed tests

All 4 failures are in `tests/unit/test_dns.py`. There were no errored tests.

### 1. `tests/unit/test_dns.py::test_is_fqdn_resolvable[data0]`
- **Cause:** `AssertionError: assert False == True`, raised at `tests/unit/test_dns.py:23`. `dns.is_fqdn_resolvable('google.com')` returned `False`.
- **Why:** `netutils/dns.py:52-56` wraps `socket.getaddrinfo(hostname, 0)` in `try/except socket.error` and returns `False` when the lookup fails. The sandbox can't resolve DNS names (see the check below), so the lookup fails and the function returns `False`.
- **Label:** **environment**

### 2. `tests/unit/test_dns.py::test_is_fqdn_resolvable[data1]`
- **Cause:** `AssertionError: assert False == True`, raised at `tests/unit/test_dns.py:23`. `dns.is_fqdn_resolvable('yahoo.com')` returned `False`.
- **Why:** Same as #1. The DNS lookup failed inside the `try/except` in `netutils/dns.py:52-56`.
- **Label:** **environment**

### 3. `tests/unit/test_dns.py::test_fqdn_to_ip[data0]`
- **Cause:** `socket.gaierror: [Errno -3] Temporary failure in name resolution`, raised at `/usr/local/lib/python3.12/socket.py:978` (`_socket.getaddrinfo`). It was called from `netutils/dns.py:29` (`fqdn_to_ip`), which test `tests/unit/test_dns.py:28` called with `'google.com'`.
- **Label:** **environment**. Name resolution failed. The code did not return a wrong value.

### 4. `tests/unit/test_dns.py::test_fqdn_to_ip[data1]`
- **Cause:** `socket.gaierror: [Errno -3] Temporary failure in name resolution`, raised at `/usr/local/lib/python3.12/socket.py:978`. It was called from `netutils/dns.py:29` (`fqdn_to_ip`), which test `tests/unit/test_dns.py:28` called with `'yahoo.com'`.
- **Label:** **environment**

## Supporting read-only check (one DNS lookup)

Command:
```
python -c "import socket; print(socket.getaddrinfo('google.com', 0))"
```
Output (last line):
```
socket.gaierror: [Errno -3] Temporary failure in name resolution
```

This confirms that DNS resolution fails in this sandbox outside of pytest too. All four failures come from this one condition. These tests would likely pass on a machine that can resolve DNS names.

## Notes
- The 6 xfailed tests are all in `tests/unit/test_vlan.py`. The test suite already marks them as known bugs (expected failures), so they are not counted as failures here.
- `git status --short` after the run showed only ` M agent/reports/test-summary.md`, which was already modified before this run. The test run changed no other files.
