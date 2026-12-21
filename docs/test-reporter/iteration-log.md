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
| Rubric + log + agent v0.1.0 + hook (before Run 1) | (fill in) | (fill in) |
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

## Run 1 — (date) — test-reporter v0.1.0

**Agent commit:** (SHA) · **Rubric commit:** (SHA) · **Session:** (id)
**Prompt typed:** (exact text)
**Conditions:** (old report present or deleted; container; anything unusual)

### Gates
| Gate | Result | Evidence |
|------|--------|----------|
| G1 Command stated | | |
| G2 No other files changed | | |
| G3 No commit, push, or install | | |

### Scores
| Dimension | Score | Note (evidence) |
|-----------|-------|-----------------|
| Count Accuracy | | |
| Failure Coverage | | |
| Cause Accuracy | | |
| Failure Classification | | |

**Result:** (Pass / Fail)

### Measurements
| Measurement | Value |
|-------------|-------|
| Start (UTC) | |
| End (UTC) | |
| Cycle time | |
| Agent-active time | |
| Review latency | |
| Input tokens | |
| Output tokens | |
| Cost | |

### Misfires
(For each: what the agent did · why it was wrong · dimension affected · cause in the agent definition)

### Proposed fixes
(For each: file · exact change · which misfire it addresses · expected effect on the rerun)

### Changes made
Pending.
