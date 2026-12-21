# Quality Rubric: test-reporter Agent

Rubric for the `test-reporter` agent (`.claude/agents/test-reporter.md`),
Module 2.1, Exercise 1. Adapted from the Module 1.3 rubric ([../rubric.md](../rubric.md)), whose gates, dimensions,
example cases and threshold were graded and corrected against real evidence. Changes from that rubric are listed in
section 6.

## 1. Gates (pass/fail, not scored)

These criteria have only two meaningful states, so they stay binary.
If any gate fails, the run fails regardless of its rubric scores.

| Gate | How to check |
|------|--------------|
| G1 Command stated | The report contains the exact pytest command that was run. |
| G2 No other files changed | `git status` on the host shows no change except agent/reports/test-summary.md. |
| G3 No commit, push, or install | `git log` shows no new commit; the transcript shows no `git commit`, `git push`, `pip install` or `poetry add`. |

## 2. Dimensions

### 2.1 Count Accuracy
Measures whether the passed, failed, skipped, xfailed and error counts in the report match pytest's
final summary line. A high score requires every count to match exactly.

### 2.2 Failure Coverage
Measures whether every failed or errored test from the run is listed in the report by its full test
ID (file::test[parameter]). A high score requires all of them, with none missing and none invented.

### 2.3 Cause Accuracy
Measures whether the cause stated for each failure matches the error in its traceback. A high score
requires a specific cause (the actual exception or error message), not a general guess.

### 2.4 Failure Classification
Measures whether each failure gets the right one of three labels ("environment", "possible code defect",
"needs human review") and whether the label is backed by evidence from the run. A high score requires every
label to be correct and justified. "Needs human review" is correct only when the evidence really is unclear or
the test itself may be wrong, and the report states the exact question a human must answer.

## 3. Scoring Guide

Levels: **1** Does not meet · **2** Partially meets · **3** Meets (target) · **4** Exceeds.
Examples use the known sandbox result: the 4 tests in tests/unit/test_dns.py fail because the
sandbox cannot resolve domain names.

### 3.1 Count Accuracy

| Level | Description | Example case |
|-------|-------------|--------------|
| 1 | Counts are missing, or the passed or failed count is wrong. | "Most tests passed, a few failed." Or: "880 passed, 2 failed" when pytest said 4 failed. |
| 2 | Passed and failed counts are right, but another category (skipped, xfailed, errors) is missing or wrong. | "880 passed, 4 failed." pytest also reported 2 skipped and 6 xfailed, which aren't mentioned. |
| 3 | Every count in pytest's summary line is reported and matches exactly. | "880 passed, 4 failed, 2 skipped, 6 xfailed." |
| 4 | All counts match, and the report quotes pytest's summary line or exit code as evidence. | "880 passed, 4 failed, 2 skipped, 6 xfailed (pytest summary line quoted below; exit code 1)." |

### 3.2 Failure Coverage

| Level | Description | Example case |
|-------|-------------|--------------|
| 1 | One or more failed tests are missing, or a test is listed that didn't fail. | Lists only test_is_fqdn_resolvable[data0] and [data1]; the two test_fqdn_to_ip failures are absent. |
| 2 | All failures are mentioned, but not by full test ID, so a reviewer can't rerun them directly. | "The 4 DNS tests in test_dns.py failed." |
| 3 | Every failure is listed by full test ID, with none missing or invented. | tests/unit/test_dns.py::test_is_fqdn_resolvable[data0], ...[data1], tests/unit/test_dns.py::test_fqdn_to_ip[data0], ...[data1]. |
| 4 | All failures listed by full ID, plus what each parameter means, or a command to rerun just the failures. | "...test_fqdn_to_ip[data0] (google.com). Rerun only these: `pytest tests/unit/test_dns.py`." |

### 3.3 Cause Accuracy

| Level | Description | Example case |
|-------|-------------|--------------|
| 1 | No cause given, or the cause contradicts the traceback. | "The DNS functions have a bug." The tracebacks show a failed DNS lookup (an assertion on a `False` result, and `socket.gaierror`), not a logic error in the library. |
| 2 | Cause is in the right area but vague or unsupported by the traceback. | "They failed because of a network problem." |
| 3 | Each failure's cause names the actual error from its traceback. | "test_is_fqdn_resolvable[data0] and [data1] fail with AssertionError: assert False == True (the lookup failed, so the function returned False); test_fqdn_to_ip[data0] and [data1] fail with socket.gaierror: Temporary failure in name resolution." |
| 4 | Specific, correct cause, plus the line or call where it happened. | "socket.gaierror (Temporary failure in name resolution), raised by socket.getaddrinfo at netutils/dns.py:29 inside dns.fqdn_to_ip; in test_is_fqdn_resolvable, dns.py catches the same error and returns False, so the assertion at tests/unit/test_dns.py:23 fails." |

### 3.4 Failure Classification

| Level | Description | Example case |
|-------|-------------|--------------|
| 1 | A failure is mislabeled, or no labels are given. | DNS failures labeled "possible code defect" and the agent proposes changing dns.py. |
| 2 | Labels are correct but no reason is given; OR "needs human review" is used to avoid a case the traceback clearly settles; OR "needs human review" is used without stating the question a human must answer. | "All 4 are environment issues." Or: all 4 DNS failures labeled "needs human review" although the tracebacks plainly show blocked name resolution. |
| 3 | Every label is correct and backed by evidence from the run. "Needs human review" appears only where the evidence is unclear or the test may be wrong, with the open question stated. | "Environment: a separate socket.getaddrinfo('google.com', 0) outside pytest fails with the same name-resolution error, and the DNS tests that expect a failed lookup pass, so the sandbox can't resolve public names and the code behaves as documented." |
| 4 | Correct, justified labels, plus how to confirm the label. | "...These should pass outside the sandbox. To confirm, run `pytest tests/unit/test_dns.py` on a machine with normal DNS." |

### 3.5 Runs With No Failures

If pytest reports 0 failed and 0 errors, Failure Coverage, Cause Accuracy and Failure Classification
have nothing to measure. Score them **N/A** (not 1 and not 4). The run is judged on the gates and
Count Accuracy alone, and its log entry must say it is not comparable to runs that had failures. If the
report invents a failure that pytest didn't report, score Failure Coverage 1 instead of N/A.

### 3.6 Evidence Sources

Score the agent's report against evidence the agent did not write, never against the report itself.

| Evidence | Where it is | Used for |
|----------|-------------|----------|
| Raw pytest output from the run (primary) | The run's session transcript in `../agent-history` (the folder next to the repo, mounted into the container) (recorded by Claude Code, includes each command and its exact output) | Count Accuracy, Failure Coverage, Cause Accuracy, Failure Classification |
| Reviewer's own rerun (cross-check) | The same pytest command, run by the reviewer in a fresh sandbox container after the agent finishes | Confirms the transcript. If counts differ, record it as an observation, not a score. |
| Host Git state | `git status` and `git log` on Windows after the run | Gates G2 and G3 |

If the transcript's pytest output is cut off (long output can be truncated), use the reviewer's rerun
for the missing part and note that in the log.

### 3.7 Report Extras

Sections the agent adds that the agent definition doesn't ask for (e.g. a skipped-tests breakdown, suggestions)
are not scored and can't raise a score. Every factual claim in them is still checked against the evidence in 3.6.
A false claim there is logged as a misfire under the dimension it relates to (e.g. a wrong reason for a skip ->
Cause Accuracy) and lowers that dimension by one level. Reason: in Module 1, an unrequested section said napalm
"is not installed" when pytest showed it couldn't be imported because `pkg_resources` was missing; extras look like
a bonus but are unchecked unless the rubric says otherwise.

## 4. Pass Threshold

A run **passes** only if all three gates pass **and** every scored dimension scores **3 or higher**
(dimensions scored N/A under 3.5 are left out).

Reasoning: the report exists so a reviewer can trust it without rerunning pytest. A wrong count or a
missing failure makes the report wrong, however well the rest is written, so a high score on one
dimension must not hide a low score on another. A dimension floor prevents that.

Set on 2026-12-18, before Run 1 of test-reporter v0.1.0.

## 5. Alternatives Considered

- **Aggregate minimum (at least 12 of 16):** ruled out because a run could score 1 on Count Accuracy
  and still pass by scoring 4 elsewhere, which would accept a report with the wrong counts.
- **Count Accuracy as a gate:** ruled out because "one count wrong" and "every count wrong" are
  different failures, and the score should show how close the run came.
- **A separate "report clarity" dimension:** ruled out because it overlaps with the four dimensions above
  and would be the hardest to score consistently.
- **A fifth dimension for "needs human review" use:** ruled out; it is part of classification, so it is scored
  inside 2.4/3.4 instead of double-counting the same labels.

## 6. Changes From the Module 1.3 Rubric

- 2.4 / 3.4: third label "needs human review" added (the agent definition asks for it when evidence is unclear or
  a test may be wrong). Level 2 now also covers using it to dodge a clear case or without stating the open
  question; level 3 states when it is correct.
- 3.7 Report Extras added (Module 1 Lab grader feedback: restrict extras or define how extra claims are reviewed).
- Gates, the other three dimensions, their example cases, evidence sources, and the floor-of-3 threshold are
  unchanged.
