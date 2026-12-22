# ADR 0004: A repeatable agent task becomes a versioned agent definition whose limits are enforced by tool lists and a hook, not by the prompt

- **Status:** Accepted
- **Date:** 2026-12-21
- **Context source:** Module 2.1, Exercise 1 (agent improvement loop).
  Files: `.claude/agents/test-reporter.md`, `agent/hooks/allow-report-only.py`, `docs/test-reporter/rubric.md`,
  `docs/test-reporter/iteration-log.md`.

## Context

The unit test summary task had been run by prompt alone six times (Module 1.3, Exercise 1 and the Module 1 Lab).
Two problems carried over from those runs:

1. **The instructions lived in a prompt.** Each run depended on the prompt being retyped correctly, and the prompt
   changed between runs (Module 1.3 v1 -> v2), so it was hard to say which version produced which result.
2. **Prompt-only limits were exceeded.** In Module 1.2, Exercise 1, both agents ran commands outside the allowed
   list that only the prompt stated (iteration log 2026-11-20). A rule that exists only as text is a request, not
   a boundary.

## Decision

1. **A versioned agent definition.** The task is written once into `.claude/agents/test-reporter.md` (steps, label
   rules, report contents) and launched with `claude --agent test-reporter`. The version is tracked in the commit
   messages (`agent: test-reporter v0.1.0 ...`). Each change bumps the version and gets its own commit, naming the
   misfire and the rubric dimension it targets (v0.1.0 77f7be9, v0.1.1 6d0f19e).
2. **Tool scoping in the definition's frontmatter.** `tools: Bash, Read, Grep, Glob, Write` and
   `disallowedTools: Edit, NotebookEdit, WebFetch, WebSearch, Agent`. Bash is needed to run pytest, Read to trace
   failures, Write for the report. Edit is removed so the agent can't change code or tests to hide a failure; the web
   tools because the answer must come from this run's evidence; Agent so the whole run stays in one transcript.
3. **A PreToolUse hook enforces the single output file.** `agent/hooks/allow-report-only.py` allows Write only to
   `/workspace/agent/reports/test-summary.md` and blocks anything else with exit code 2 (fail closed).
4. **One fix per version, evaluated with the existing rubric** (ADR 0003): Run 1 -> fix -> Run 2, compared dimension
   by dimension.

## Alternatives considered

- **Keep using a prompt:** rejected. There's no version history, and the limits are only requests (Module 1.2
  evidence above).
- **A skill instead of an agent:** rejected. A skill adds instructions to the current session but keeps that
  session's tools; the agent definition gives the task its own restricted tool set.
- **Rely on `disallowedTools` alone for write safety:** rejected. Write must stay available for the report, so
  without the hook it could write any file. The hook narrows Write to one path.
- **Claude Code permission rules (allow/deny lists) in the container settings:** not chosen for this exercise. They
  would apply to every session in the container, not just this agent. Still an open item for per-session command
  limits.
- **Fixing several Run 1 problems at once:** rejected. With one change per version, Run 2 shows the effect of that
  change alone (Fix 1 only; the `git status` and `tail -150` items held back).

## Consequences

- Run 1 -> Run 2 showed the loop working: Failure Classification 3 -> 4 after changing the definition's own
  prediction wording (`docs/test-reporter/iteration-log.md`).
- The tool lists don't limit what Bash can run. The agent still ran `git status` (read-only) in both runs, a
  command outside its steps. Narrowing Bash needs permission rules or a Bash hook, which is an open item.
- `Grep` and `Glob` are listed but weren't available in Claude Code 2.1.327; the agent used `sed` through Bash.
  The definition should match the tools that actually exist.
- The hook is a Python script mounted from the repo, so it changes with the repo and is reviewed in Git like any
  other code.
- This is the starting point for the capstone's subagent scoping ADR and role-to-tool access matrix: each future
  subagent gets a definition, a tool list justified tool by tool, and an enforced output boundary.
