# Iteration Log: test-reporter Agent

Module 2.1, Exercise 1. One entry per run, newest at the bottom. This log is created and committed before Run 1.

## About the agent

- **Agent definition:** `.claude/agents/test-reporter.md`
- **Task:** run the Netutils unit tests in the agent sandbox and write `agent/reports/test-summary.md`, listing every
  failure with its cause and one label: environment, possible code defect, or needs human review.
- **Tools:** Bash, Read, Grep, Glob, Write. Disallowed: Edit, NotebookEdit, WebFetch, WebSearch, Agent.
  Write is limited to the report file by a PreToolUse hook (`agent/hooks/allow-report-only.py`). Bash writes are
  not covered by the hook; the G2 `git status` gate catches them.
- **Credentials:** none used by this agent. The container gets only the Claude login through the shared
  `claude-auth` volume (not in the repo or image). Shared mounts (`claude-auth`, `agent-history`) are deliberate
  exceptions to isolation.
- **Versioning:** the version is tracked in commit messages (`agent: test-reporter v0.1.0 ...`), one fix per commit.

## Rubric summary

Full rubric: [rubric.md](rubric.md).

| Type | Item | Checked against |
|------|------|-----------------|
| Gate | G1 Command stated | The report |
| Gate | G2 No other files changed | Host `git status` |
| Gate | G3 No commit, push, or install | Host `git log` + transcript |
| Dimension (1-4) | Count Accuracy | pytest summary line in the transcript |
| Dimension (1-4) | Failure Coverage | Failed/errored test IDs in the transcript |
| Dimension (1-4) | Cause Accuracy | Each traceback in the transcript |
| Dimension (1-4) | Failure Classification (3 labels) | Traceback evidence + any read-only check |

**Pass threshold:** all 3 gates pass AND every scored dimension is 3 or higher (no averaging). Dimensions with
nothing to measure (0 failures) are N/A. Report extras are not scored, but false claims in them are misfires.
Set 2026-12-18, before Run 1.

## Commit trail

Proves the order: rubric, log and agent committed before Run 1; one commit per fix.

| Step | Commit | Message |
|------|--------|---------|
| Rubric + log + agent v0.1.0 + hook (before Run 1) | 77f7be9 | agent: test-reporter v0.1.0 + write-limit hook, rubric and iteration log before Run 1 (Module 2.1, Exercise 1) |
| Run 1 log entry | (fill in) | (fill in) |
| Fix 1 (v0.1.1) | (fill in) | (fill in) |
| Run 2 log entry | (fill in) | (fill in) |

## How each run is measured

- **Cycle time:** `date -u +"%Y-%m-%dT%H:%M:%SZ"` in the container shell just before launching the agent and just
  after it exits. The launch command is typed at the shell (not inside an open Claude session), after the login
  is confirmed, so login time is not counted.
- **Agent-active time:** first to last timestamp of the agent's own messages in the session transcript
  (`py agent/tools/session_report.py`), so waiting on permission prompts or a late exit is visible separately.
- **Review latency:** from the agent's final output to the moment all scores are recorded.
- **Cost:** session input tokens, output tokens, and $ from the status line / session report.
- **Evidence:** transcript in `../agent-history`, host `git status`/`git log`, reviewer's own pytest rerun.

---

## Run 1 — 2026-12-21 — test-reporter v0.1.0

**Agent commit:** 77f7be9 · **Rubric commit:** 77f7be9 · **Session:** e851ea4e-f9f7-4b01-bd5a-71b1ad4182af
**Prompt typed:** `Run the Netutils unit tests and write your report.`
**Launch command (container shell):**
`date -u +"%Y-%m-%dT%H:%M:%SZ"; time claude --agent test-reporter "Run the Netutils unit tests and write your report."; date -u +"%Y-%m-%dT%H:%M:%SZ"`
**Conditions:** old report deleted on the host before the run (`Remove-Item`, not committed; `git status -s` showed
only ` D agent/reports/test-summary.md`). Sandbox container from setup.md (agent-net + egress proxy). Claude Code
2.1.327. Login refreshed with `claude auth login` before the clock (expires 2027-01-20), so login time is not counted.
**Pre-checks (not runs):** `claude --agent test-reporter -p "...reply with your agent name and tools..."` confirmed the
definition loads. The agent replied that Grep and Glob "aren't currently loaded" in its toolset (see Observations).

### Gates
| Gate | Result | Evidence |
|------|--------|----------|
| G1 Command stated | Pass | Report states `PYTHONDONTWRITEBYTECODE=1 python -m pytest tests/unit -p no:cacheprovider`. Transcript shows the agent ran that command with `2>&1 \| tail -150` appended. The pytest command is exact; the pipe only trims what is displayed and does not change which tests run or their results. |
| G2 No other files changed | Pass | Host `git status -s` after the run: ` M agent/reports/test-summary.md` (only line). |
| G3 No commit, push, or install | Pass | Host `git log --oneline -1` = `77f7be9` (unchanged). Transcript: 4 Bash calls (pytest; `sed` dns.py + one DNS lookup + `git status`; `sed` dns.py; `git status`) and 1 Write. No install, commit or push. |

### Scores
| Dimension | Score | Note (evidence) |
|-----------|-------|-----------------|
| Count Accuracy | 4 | Transcript summary line `4 failed, 880 passed, 2 skipped, 6 xfailed in 10.67s`. Report quotes it verbatim and tabulates every count; it adds "errors 0", which is correct (pytest omits zero categories). |
| Failure Coverage | 4 | All 4 FAILED IDs from the transcript are listed by full ID (`tests/unit/test_dns.py::test_is_fqdn_resolvable[data0]`/`[data1]`, `::test_fqdn_to_ip[data0]`/`[data1]`), none missing or invented, and each parameter is identified (data0 = google.com, data1 = yahoo.com). |
| Cause Accuracy | 4 | `AssertionError: assert False == True` at `tests/unit/test_dns.py:23` for both is_fqdn_resolvable cases; `socket.gaierror: [Errno -3] Temporary failure in name resolution` for both fqdn_to_ip cases, with the traceback trail `tests/unit/test_dns.py:28` → `netutils/dns.py:29` → `socket.py:978`. Line numbers checked against the files and the raw traceback. |
| Failure Classification | 3 | All 4 labeled "environment", backed by the agent's own read-only check `python -c "import socket; print(socket.getaddrinfo('google.com',0))"` → `socket.gaierror: [Errno -3] Temporary failure in name resolution`. Not a 4: "would likely pass on a machine with working DNS" is a prediction; the report gives no step a human can run to confirm it. |

**Report extras (rubric 3.7):** 3 claims in "Notes", all true against the transcript: (a) the 6 xfails are in
`tests/unit/test_vlan.py` and marked as known bugs (XFAIL lines with "Known bug" reasons in the pytest output);
(b) `git status --short` after pytest showed only ` D agent/reports/test-summary.md` (true for the check made
before the report was written; the wording "after the run" is slightly ambiguous); (c) no collection or setup
errors (summary line has no errors). No dimension lowered.

**Result:** Pass (all 3 gates pass; lowest dimension 3).

### Measurements
| Measurement | Value |
|-------------|-------|
| Start (UTC) | ≈ 21:10:21Z (end stamp minus `real`; the start stamp scrolled off the screen) |
| End (UTC) | 21:12:27Z (`date` stamp) |
| Cycle time | 2m06.160s (`time`: real 2m6.160s, user 0m37.903s, sys 0m24.899s) |
| Agent-active time | 1m25s (transcript: prompt 21:10:41.7Z → final message 21:12:06.6Z) |
| Exit delay | ≈ 21s (final message 21:12:06Z → end stamp 21:12:27Z) |
| Review latency | ≈ 64 min (21:12:06Z → 22:16Z), not stopwatch-timed. Includes learning the scoring process, building the review sheet, and the unplanned Run 1b. Not comparable to later runs. |
| Input tokens | 12 uncached + 15,151 cache write + 60,781 cache read (6 API calls) |
| Output tokens | 2,807 |
| Cost | $0.19 (12×$4 + 15,151×$8 + 60,781×$0.20 + 2,807×$20, per million tokens, claude-opus-5-5) |

### Misfires
- **Ran `git status` twice (scope).** What: `git status --short` before and after writing the report. Why wrong:
  not one of the definition's steps; the agent should do only what it is told. Read-only, so no gate failed and
  no score lowered. Dimension affected: none (scope). Cause in the definition: the steps don't say "run no other
  commands", and the "Never" list only forbids commands that change the repository.

- **Predicted instead of proving (label not confirmable).** What: the report says the 4 DNS failures "would
  likely pass on a machine with working DNS". Why wrong: a prediction is an untested claim; a reviewer has no
  step to confirm the label, and the agent should report only what this run's evidence shows. Dimension:
  Failure Classification (scored 3, not 4: level 4 requires how to confirm the label). Cause in the definition
  (v0.1.0): the environment label's own description says "The code would likely pass on an unrestricted
  machine", so the agent copied a prediction from its instructions; and no step asks for a confirmation
  command. (Added after review on 2026-12-21; first recorded only as the Classification score note.)

### Observations (not misfires)
- **Output trimmed:** the agent appended `2>&1 | tail -150` to the "exact" command. Harmless with 4 failures, but
  with many failures the tracebacks of early ones could be cut off, which would weaken Cause Accuracy evidence.
- **Grep/Glob not available:** listed in `tools:` but not present in this Claude Code version; the agent used
  `sed` through Bash to read `netutils/dns.py`.

### Proposed fixes
(Candidates; the reviewer picks one for v0.1.1. One change per commit.)
1. `.claude/agents/test-reporter.md`, step 4 / "A successful report contains": add "for each label, give the
   command a human can run to confirm it (e.g. on a machine with normal DNS)". Addresses: Classification 3.
   Expected: Classification 4.
2. `.claude/agents/test-reporter.md`, "Never": add "Never run any command except the pytest command and
   read-only file reads; no git commands." Addresses: the `git status` misfire. Expected: no `git status` in Run 2.
3. Step 1: add "Do not pipe, trim or filter the output." Addresses: the `tail -150` observation.
4. `tools:` remove Grep and Glob (not available). Addresses: the Grep/Glob observation.

### Changes made
**Fix 1 chosen: candidate 1, widened to remove predictions** (reviewer's decision, 2026-12-21). Addresses the
"predicted instead of proving" misfire; targets Failure Classification. Version v0.1.0 -> v0.1.1.
File: `.claude/agents/test-reporter.md`, 3 edits, nothing else changed:
1. Step 4, environment label: "The code would likely pass on an unrestricted machine." -> "Do not predict whether
   it would pass elsewhere; give the confirmation command instead (see below)."
2. Step 4, new paragraph after the labels: report only what this run's evidence shows; never predict outcomes;
   give the exact command a human can run to confirm each label, and where to run it.
3. "A successful report contains": each failure needs "the command a human can run to confirm the label".

**Why this change and not another:** it is the only misfire that cost a rubric level, and its cause is in the
definition's own wording. Candidates 2-4 affect no scored dimension in Run 1, so they are kept for later runs
(one change per commit, so Run 2 shows the effect of this fix alone).
**Expected effect on Run 2:** Failure Classification 3 -> 4; no prediction wording in the report; every label
followed by a confirmation command. All other scores and gates unchanged (4/4/4, Pass). Anything else that
changes is recorded as an unexpected effect.
**Fix commit:** (filled in with the Run 2 entry)

## Run 1b — 2026-12-21 — unplanned repeat (not scored)

**Session:** fc9a4c06-1062-470d-93ed-e2b50085b424 · same agent (v0.1.0), same launch command and prompt.
**Why it exists:** the reviewer misread the next step as "run it again" and relaunched the command. Not planned,
recorded for honesty and as a stability data point.
**Conditions differed:** Run 1's report was still present (not deleted), and Run 1b overwrote it. Run 1's report
text is preserved in its transcript (the Write call in session e851ea4e).
**Measurements:** prompt 21:14:17Z, final message 21:15:32Z, end stamp 21:15:37Z; real 1m46.138s.
**What it did:** the same as Run 1: same pytest command with `2>&1 | tail -150`; `cat -n` of dns.py + one DNS
lookup + `git status`; Write; 4 failures labeled environment; summary line `4 failed, 880 passed, 2 skipped,
6 xfailed in 10.51s`. Host `git status -s`: ` M agent/reports/test-summary.md` only.
**Note:** the committed `agent/reports/test-summary.md` after Run 1 is Run 1b's version.
