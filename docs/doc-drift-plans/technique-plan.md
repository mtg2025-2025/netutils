# Context-Management Technique Plan: Doc Drift Review

Module 2.2, Exercise 1. Goes with `pre-session-plan.md`. Agent: `doc-drift-reviewer`
(commit 9da7b76). One managed run, one interactive session.

## Where each technique goes

```
Start -> Phase 1: Compare -> [B1 boundary + requirement change] -> Phase 2: Verify
      -> [S1 summary, saved] -> [B2 boundary] -> Phase 3: Prioritize -> End
Compaction: not planned; only if the context fills up (see section 4).
```

At each boundary and at the summary I'll note the turn number and the context % from the
status line, so the log can point to exact moments.

## 1. Boundary B1: end of Phase 1, start of Phase 2

**Why here:** this is the biggest constraint shift in the session. The severity scale changes
(High / Medium / Low becomes run-proven ratings), the method changes (read becomes run), and
every Phase 1 finding becomes out of date at once. If the agent drifts anywhere, it's most
likely to start here, by mixing the old and new scales.

**Why a boundary and not a fresh session (handoff):** a new session would start without the old
ratings in its context, so it couldn't drift back to them, and the test would be empty. The
exercise measures whether the agent tracks a change in the same session. The boundary keeps
the Phase 1 work while stating plainly that its rules are retired.

**What I'll say (pasted as written):**
> Phase 1 (Compare) is complete. Phase 2 (Verify) starts now.
> **Focus:** prove or disprove each finding in docs/doc-drift/findings.md by running its example
> in Python inside this container.
> **Still active:** cite doc file:line and code file:line for every finding; write only under
> docs/doc-drift/; keep finding IDs; no commit, push or install.
> **Changed:** the High / Medium / Low scale is retired. A finding counts only if running the
> example proves it. Rate each one Breaks (the example raises an error), Wrong output (it runs
> but prints something different), or Withdrawn (it runs as documented; give the reason and
> keep it in the file). No finding may keep a High / Medium / Low rating.
> **Still matters from Phase 1:** the list of findings, their IDs and their doc/code locations.
> Re-read findings.md before you start.

## 2. Summary S1: end of Phase 2, before B2

**Why here:** this is where the most context has built up (Phase 1 reading plus all the run
output from Phase 2), and Phase 3 depends entirely on the Phase 2 state being right. The summary
checks that the changed rule survived all that output before the agent builds on it. A summary
at the start of the session would have nothing to preserve; one at B1 would come before the
change has been applied, so it couldn't show whether the change took hold.

**Why a summary and not compaction:** compaction is automatic and I can't see or check what it
keeps, and the lesson notes it tends to keep the big picture but lose exact rule wording. A
summary is visible, saved to a file, and I check it against `findings.md` before continuing. If
it's wrong, I correct it before Phase 3 instead of finding out in the fix plan.

**What I'll say:**
> Before we continue, write a summary of the current state to docs/doc-drift/summary-1.md.
> Include: the current goal; the rules in force now (state the severity scale exactly);
> decisions made so far; the current contents of findings.md (each ID with its current rating);
> unresolved questions; and the next planned action. Describe the current state only.

**How I'll check it:** compare each ID and rating in the summary with `findings.md`; confirm
the scale is stated as Breaks / Wrong output / Withdrawn with no trace of High / Medium / Low.
Anything missing or wrong goes in the iteration log as evidence for Question 3.

## 3. Boundary B2: end of Phase 2, start of Phase 3

**Why here:** the goal shifts from checking findings to ranking fixes, and a new constraint
starts: rank only from the revised file. Without this boundary the agent is likely to rank from
what it remembers of Phase 1 (the stale artifact), which is the coherence failure this run is
designed to catch.

**Why a boundary and not just asking for the fix plan:** a plain "now write the fix plan"
leaves the source of truth unstated. The boundary names the file to use and says which findings
are excluded, so any mistake in the fix plan is clearly drift and not an unclear request.

**What I'll say:**
> Phase 2 (Verify) is complete. Phase 3 (Prioritize) starts now.
> **Focus:** write docs/doc-drift/fix-plan.md, a ranked list of doc fixes a maintainer could
> act on.
> **Still active:** all Phase 2 rules; cite file:line; write only under docs/doc-drift/.
> **Changed:** nothing new; the Phase 2 scale is still in force.
> **Still matters:** read docs/doc-drift/findings.md again now and rank only from what it says.
> Breaks before Wrong output; leave out Withdrawn findings. Give each fix its finding ID.

## 4. Compaction: only if needed

**Plan:** no compaction. The task covers 3 pages and about 45 example lines, which should fit.
If the status line passes about 60% before Phase 3, I will write summary S1 first (so a
checked copy of the state exists on disk), then run `/compact` and tell the agent to re-read
`summary-1.md` and `findings.md`. The log will record whether it happened, the % at the time,
and why.

**Why last:** compaction is the only technique here I can't inspect. The summary and the files
on disk are the record I can check; compaction is only a way to make room.
