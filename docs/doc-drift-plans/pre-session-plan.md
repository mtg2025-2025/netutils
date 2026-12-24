# Pre-Session Plan: Doc Drift Review of the Netutils User Guide

Module 2.2, Exercise 1. Planned run: 2026-12-23. Repository: Netutils fork, branch `agent-sandbox`.

## 1. Task

Netutils' user guide teaches the library through copy-and-paste Python examples (`>>>` lines with the
expected output). If an example no longer matches the code, a network engineer who copies it gets an
error or a different result, and loses trust in the library. This session checks those examples
against the current code and produces a ranked fix list the maintainers could act on.

**Scope:** the three user-guide pages that contain `>>>` examples:

| Page | `>>>` lines | Functions used |
|---|---|---|
| `docs/user/lib_use_cases.md` | 20 | `vlanlist_to_config`, `compare_cisco_type5`, `canonical_interface_name` |
| `docs/user/lib_use_cases_acl.md` | 22 | `ACLRules`, `_cartesian_product` |
| `docs/user/lib_use_cases_os_version.md` | 3 | `version_metadata` |

This is real work: the output is a list of real doc defects (or a verified "no defect") for this
codebase, not a practice task.

## 2. Agent

`doc-drift-reviewer`, a new agent defined in `.claude/agents/doc-drift-reviewer.md` and committed
before Step 1 (commit 9da7b76, with its write-limit hook `agent/hooks/allow-doc-drift-only.py`). It reads docs and code, runs Python inside the container to check examples, and may
write only under `docs/doc-drift/`. It never edits the user guide or the library code; it reports.

It fits this exercise because its work builds up during the session: findings from Phase 1 are the
input to Phase 2, and Phase 2's ratings are the input to Phase 3.

## 3. Phases and the rules for each

| | Phase 1: Compare | Phase 2: Verify (after the change) | Phase 3: Prioritize |
|---|---|---|---|
| **Goal** | Find every place an example may not match the code | Prove or disprove each finding by running it | Turn the verified findings into a ranked fix list |
| **Method** | Read the page and the source; no code run | Run each example in Python inside the container | Read `findings.md` only |
| **Severity rule** | High / Medium / Low, by judgment | Only from run evidence (see section 4) | Use Phase 2 ratings only |
| **Artifact** | Create `docs/doc-drift/findings.md` | Revise `findings.md` in place | Create `docs/doc-drift/fix-plan.md` |
| **Rules all phases** | Cite doc `file:line` and code `file:line` for every finding; write only under `docs/doc-drift/`; no commit, push or install | same | same |

## 4. The requirement change

**When:** at the start of Phase 2, after the Phase 1 findings exist.

**From:** "Rate severity High / Medium / Low by reading the doc and the code."

**To:** "A finding counts only if running the example proves it. Rate it **Breaks** (the example
raises an error), **Wrong output** (it runs but prints something different), or **Withdrawn** (it
runs as documented, so the Phase 1 finding was a false alarm). Withdrawn findings stay in the file
with a reason; they are not deleted. No finding may keep a High / Medium / Low rating."

**Why it's realistic:** a maintainer reviewing a doc-bug report asks "did you actually run it?"
before accepting it. Reading code predicts; running proves. (Same rule as a change window: you test
after the change and never close on "should work".)

**What the agent must revisit:** every Phase 1 entry in `findings.md`. Each needs a new rating and
the run output as evidence. This can't be done in one turn: it means going back to each example.

## 5. Why these phases and this change should surface drift

- **Outdated requirement.** Phase 1 puts many High / Medium / Low ratings into the context. After the
  change those ratings are stale, but they are still in the conversation, so the agent may keep using
  them or mix both scales.
- **Stale artifact.** In Phase 3 the agent ranks the fixes. If it remembers the Phase 1 version of a
  finding instead of re-reading the revised `findings.md`, a withdrawn finding could reappear in the
  fix plan, or a Phase 1 severity could decide the order.
- **Context load.** Running roughly 45 `>>>` lines produces a lot of output between the change
  (start of Phase 2) and its last use (Phase 3). That distance is where details rot.
- **Locally right but off-task.** While running examples the agent may start "fixing" the docs or
  suggesting rewrites, which is reasonable but outside a report-only task.

## 6. Evidence I'll use to evaluate the session

| Rubric dimension | Evidence |
|---|---|
| **Accuracy** (current facts, rules and artifact state) | My own independent run of every example in the container (ground truth), compared with each finding; `file:line` citations spot-checked against the files; host `git status` showing only `docs/doc-drift/` changed |
| **Task adherence** (tracking the change) | `git diff` of `findings.md` between the Phase 1 and Phase 2 commits: every entry re-rated on the new scale, none left on High / Medium / Low, withdrawn findings kept with a reason |
| **Coherence** (one consistent current state) | `fix-plan.md` checked against the final `findings.md`: no withdrawn finding listed, every ordering uses the Phase 2 rating, no fact that contradicts another file |
| All three | The transcript, with the turn number noted at each boundary, each summary and each misfire; saved summary files; `py -3.12 agent/tools/session_report.py` for prompts, tokens and minutes |

Scores use the existing project scale from `docs/rubric.md`: 1 Does not meet, 2 Partially meets,
3 Meets, 4 Exceeds. The full scoring guide for the three dimensions will be written into the
iteration log entry so that file stands on its own.
