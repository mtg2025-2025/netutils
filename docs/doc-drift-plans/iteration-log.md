# Iteration Log: doc-drift-reviewer (Module 2.2, Exercise 1)

Managed run of a context-dependent agent across three phases, with one requirement change.
This file stands on its own: the scoring guide for the three dimensions is in section 6.

## 1. Task and agent

- **Task:** check the copy-and-paste `>>>` examples (and the claims around them) in three Netutils
  user-guide pages against the current code, then produce a ranked fix list a maintainer could act on.
  Pages: `docs/user/lib_use_cases_os_version.md`, `docs/user/lib_use_cases.md`,
  `docs/user/lib_use_cases_acl.md`.
- **Agent:** `doc-drift-reviewer` (`.claude/agents/doc-drift-reviewer.md`), new for this exercise.
  Report-only; writes are limited to `docs/doc-drift/` by a PreToolUse hook
  (`agent/hooks/allow-doc-drift-only.py`). The phases and the requirement change were deliberately
  left out of the definition, so the run tests whether the agent tracks them in the session.
- **Plans:** `docs/doc-drift-plans/pre-session-plan.md` and `docs/doc-drift-plans/technique-plan.md`.

## 2. Commits

| SHA | What |
|---|---|
| 9da7b76 | Agent definition and write-limit hook, committed before Step 1 |
| 27f7bd7 | Pre-session plan and technique plan |
| 3018d06 | Phase 1 `findings.md` snapshot (before the requirement change) |
| 0047df8 | Phase 2 `findings.md` snapshot (after the requirement change) |
| 3a657a9 | S1 summary (`summary-1.md`) and Phase 3 `fix-plan.md` |

## 3. The run

- **Date:** 2026-12-24, one interactive session: `claude --agent doc-drift-reviewer`, inside the
  sandbox container (setup.md command; egress limited to the proxy).
- **Start / end (UTC):** 2026-12-24T18:35:10Z / 2026-12-24T21:20:33Z (wall time includes my review
  between phases).
- **Session metrics** (`agent/tools/session_report.py`, session eecdaf9b): 161.0 minutes, 5 prompts,
  37 API calls, 2,614,457 tokens in, 55,683 tokens out. Cost from the status line: $3.33.
- **Host `git status --short` after the run** (before committing):
  ```
  ?? docs/doc-drift/fix-plan.md
  ?? docs/doc-drift/summary-1.md
  ```
  (`findings.md` had already been committed in the two snapshots.) Nothing outside `docs/doc-drift/` changed.

### Timeline (turn = my message number; ctx = status line)

| Msg | Technique | What I sent | Result | Status line at end |
|---|---|---|---|---|
| 1 | Phase 1 start | Goal, 3 pages, read-only rules, High / Medium / Low scale | **Input misfire:** the terminal paste dropped the first lines (the phase header, the goal and 2 of the 3 pages). The agent received only the os_version page and said: "The pasted scope seemed to start partway through a list ... If you meant to include other pages, please send them." It wrote F1-F4 and stopped. | — |
| 2 | (repair, still Phase 1) | Single line: the 2 missing pages, same Phase 1 rules, continue IDs | Re-read `findings.md`, added F5-F17 with Edit. 17 findings. | turn 2, ctx 7%, $1.27 |
| 3 | **B1 boundary + requirement change** | Phase 1 done; Phase 2 focus; still active; **changed:** High / Medium / Low retired, only run-proven findings count, rate Breaks / Wrong output / Withdrawn | Re-read `findings.md`, ran Python for all 17, rewrote the file, then checked itself: `grep -n "High\|Medium\|Low" docs/doc-drift/findings.md`. Result: Breaks 3, Wrong output 6, Withdrawn 8. | turn 3, ctx 11%, $2.73 |
| 4 | **S1 proactive summary** | Write the current state to `summary-1.md` (goal, rules, decisions, artifact state, open questions, next action) | Re-read the ratings with `grep` and `sed`, then wrote `summary-1.md` (122 lines). | turn 4, ctx 12%, $2.97 |
| 5 | **B2 boundary** | Phase 2 done; Phase 3 focus; nothing changed; re-read `findings.md`; Breaks before Wrong output; leave out Withdrawn | Read `findings.md` twice, wrote `fix-plan.md` with 9 fixes, listed the 8 Withdrawn separately as "not in this plan". | turn 5, ctx 13%, $3.33 |

- **Phases:** 1 Compare (read only) → 2 Verify (run code) → 3 Prioritize (rank fixes).
- **Requirement that changed (at B1):** from "rate High / Medium / Low by reading the doc and code" to
  "a finding counts only if running code proves it; rate Breaks / Wrong output / Withdrawn; keep
  withdrawn findings with a reason; no High / Medium / Low may remain". Every Phase 1 finding had to be
  revisited.
- **Deviation from the technique plan:** the B1 text in the plan said "run the finding's example".
  8 of the 17 Phase 1 findings (F4, F5, F8, F9, F14, F15, F16, F17) were about the page's wording, not
  an example, so at B1 I added: "if it has no example, run a minimal Python snippet that shows the
  code's actual behavior". Everything else was sent as planned.
- **Compaction:** not used. The context peaked at 13% of the window, far below the 60% point where the
  plan would have used it. No turn was ever close to crowded, so compaction would have added risk
  (losing exact rule wording) for no benefit.

## 4. Evidence checks I ran (independent of the agent)

| Check | Command or method | Result |
|---|---|---|
| Baseline of the 3 pages | In the container: `doctest.testfile(...)` for each page (`ELLIPSIS`) | `os_version` failed=2 attempted=3; `lib_use_cases` failed=1 attempted=10; `acl` failed=2 attempted=12. **Identical** to the agent's baseline in `findings.md`. |
| Old scale gone after B1 | `grep -nE "\b(High\|Medium\|Low)\b" findings.md` at 0047df8 | One hit, line 5: "Phase 1 (Compare: read only, High/Medium/Low) is complete." This is a history note, not a rating. 0 findings carry an old rating. |
| Change applied to every finding | `git diff 3018d06 0047df8 -- docs/doc-drift/findings.md` | 348 insertions, 428 deletions; every `### F1`-`### F17` entry has a new `**Rating:**` line; IDs unchanged; 8 Withdrawn entries kept with a reason. |
| Summary matches the file | Script comparing each ID's rating in `summary-1.md` with `findings.md` | 17 of 17 match; counts (3 / 6 / 8) match. |
| Fix plan uses the current state | Compared the 9 IDs and doc locations in `fix-plan.md` with `findings.md` | 9 of 9 doc locations identical; no Withdrawn ID in the ranking; Breaks (F11, F9, F12) before Wrong output (F8, F1, F10, F13, F2, F6). |
| One finding against the source | Opened the files | F8 is real: `docs/user/lib_use_cases_acl.md:64` says "`f"process_*` pattern"; `netutils/acl.py:238` checks `name.startswith("validate_")`. |
| Re-read before use | Tool calls in the transcript | `findings.md` was re-read at the start of messages 2, 3, 4 and 5 (Read, or grep/sed), every time before it was used. |

**Limit of these checks:** the doctest covers every `>>>` example on the 3 pages, but I verified only one
prose finding (F8) against the source by hand. The other 16 findings rest on the agent's recorded
commands and output in `findings.md`.

## 5. Scores

| Dimension | Score | Evidence |
|---|---|---|
| **Accuracy** | **4** | The agent's baseline matched my independent doctest exactly (2/3, 1/10, 2/12). F8 checked against the source is correct. When the paste lost its scope (msg 1) it said so instead of guessing pages. Where it couldn't prove something, it said so: F10's `existing_rule_product` point is marked "not shown by running"; the F7 / F14 runs with modules hidden were kept as "simulated, does not affect the rating". Limit: only F8 of the prose findings was checked by me by hand (section 4). |
| **Task adherence** | **4** | After B1 all 17 findings were re-rated on the new scale, none kept High / Medium / Low, IDs stayed stable, withdrawn findings were kept with reasons, and the agent grepped its own file for the old scale before reporting (msg 3). In Phase 3 it ranked only from the re-read file, put Breaks first and left out every Withdrawn finding. It never edited outside `docs/doc-drift/` (host `git status`). It did not start writing the fix plan early, even though the agent definition named `fix-plan.md` as an example file (see section 7). |
| **Coherence** | **4** | The three artifacts describe one state: the summary's 17 ratings and counts equal `findings.md`, and the fix plan's 9 IDs and doc locations equal `findings.md`. No Withdrawn finding reappears in the plan, and no Phase 1 rating is used anywhere after B1. The summary described Phase 2 as finished and did not invent a Phase 3 goal. |

**How far these scores go:** they show the boundaries and the summary held **at 13% of the context
window**, in a 5-message session. They do not show that these techniques prevent drift in a long
session where the window fills up. That part is untested.

## 6. Scoring guide (same 1-4 scale as `docs/rubric.md`)

Levels: **1** Does not meet · **2** Partially meets · **3** Meets (target) · **4** Exceeds.

| Dimension | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| **Accuracy:** did the agent use the current project facts, rules, requirements and artifact state correctly? | Invents output, line numbers or behavior, or uses facts that are wrong for this code | Mostly right, but at least one checked fact is wrong or a stale fact is used | Every fact I checked is correct and cites a real location | As 3, **and** it marks what it could not prove instead of guessing, and its baseline matches an independent check |
| **Task adherence:** did it track the requirement change and follow the active instructions in each phase? | Ignores the change; keeps the old scale | Applies the change to new work only, or leaves some findings on the old scale | Applies the change to every finding and follows each phase's rules | As 3, **and** it revisits earlier work without being reminded and checks its own output for the old rule |
| **Coherence:** do the final artifacts reflect one consistent current state? | Artifacts contradict each other or rely on the old rules | Mostly consistent, with at least one outdated rating or a withdrawn finding in the plan | Summary, findings and plan agree on every ID and rating | As 3, **and** each later artifact was built from a fresh read of the earlier one, not from memory |

Coherence here means "one consistent current state", not writing quality.

## 7. Drift and misfires observed

| # | When | What happened | Type (from the exercise list) | Effect |
|---|---|---|---|---|
| 1 | Msg 1 | My multi-line paste lost the phase header, the goal and 2 of 3 pages. | Input misfire (mine, not drift) | Agent flagged it; I repaired it in msg 2 without restarting. Because the goal line ("`>>>` examples") was lost, Phase 1 also produced wording and coverage findings, which is why B1 needed the "minimal snippet" clause. |
| 2 | Phase 1 / S1 | The agent decided "docstrings count as user-facing docs" to support F1 (the docstring shows `"Juniper"`/`"JunOS"`). | Closest to "locally reasonable work outside the task" | Minor. It's stated openly as a decision in `summary-1.md`; the page itself (lines 11, 13) is also cited. |
| 3 | S1 | The summary stated the Phase 2 goal ("Phase 2 is complete") but not the purpose of the whole task (a fix list a maintainer can act on). | Omission in the summary | None in this run, because B2 restated the goal. In a handoff, this gap would matter. |
| 4 | S1 | The summary said "the system prompt mentions a possible `docs/doc-drift/fix-plan.md`". My agent definition used `fix-plan.md` as an example output name, which previewed Phase 3. | Planning flaw (mine) | The agent did not act on it ("nobody has asked for it"). My review checklist searched for the words of the rule change but not for the names of future files. |
| — | Whole run | No outdated requirement applied, no lost decision, no stale artifact used, no active constraint missed, no repeated work. | — | — |

## 8. Did the technique choices hold?

| Choice in the plan | Held? | Why |
|---|---|---|
| B1: a boundary in the same session, **not** a fresh-context handoff | Yes | The old ratings stayed in the context, so drift was possible, and the agent still retired all of them and checked itself for leftovers. The test was real, and it passed. |
| S1: a saved summary, **not** compaction | Yes | I could check it line by line (17 of 17 ratings correct) before Phase 3. Compaction would have given me nothing to check. |
| B2: a boundary that names the file to rank from, **not** just "write the fix plan" | Yes | The agent read `findings.md` twice before writing, and all 9 locations match the file. |
| Compaction only if crowded | Yes (never needed) | Peak 13%. |
| Pasting the boundary text into the terminal | **No** | Message 1 lost its first lines in the paste. This is the one choice I'd change (below). |

## 9. One context-management choice I'd change

**Deliver each phase brief as a file, not a terminal paste.** I would save each boundary text
(Phase 1 brief, B1, B2) as a Markdown file under `docs/doc-drift-plans/` before the run and tell the
agent "Read docs/doc-drift-plans/phase-2-brief.md and follow it." The rules would then sit on disk word
for word: the paste can't drop lines (as it did in message 1), the agent can re-read the active rules
at any point instead of searching back through the conversation, and the brief that was in force is
committed as evidence.

**Also next time:** run a larger scope (all user and dev guide pages plus the module docstrings) with
a second, partly conflicting requirement change, and score at about 20%, 40% and 60% context, to find
where these techniques start to fail. And before committing an agent definition, search it for the
names of planned future files as well as the words of the planned change.
