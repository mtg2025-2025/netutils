# Doc drift review: summary of current state (summary 1)

## Current goal

Phase 2 (Verify) is **complete**. Its goal was to prove or disprove each finding in
`docs/doc-drift/findings.md` by running Python in this container:
- If a finding has an example, run it.
- If it doesn't, run a minimal snippet that shows what the code actually does.

The review covers three pages:
- `docs/user/lib_use_cases_os_version.md` (F1-F4)
- `docs/user/lib_use_cases.md` (F5-F7)
- `docs/user/lib_use_cases_acl.md` (F8-F17)

## Rules in force now

- **Severity scale (exact):** A finding counts only if running code proves it. Each finding
  gets one of these ratings:
  - **Breaks:** the example or snippet raises an error where the page says it works.
  - **Wrong output:** it runs but gives a different result than the page says.
  - **Withdrawn:** the code behaves as the page says. Give the reason and keep it in the file.

  No finding may keep a High / Medium / Low rating.
- Every finding cites the doc `file:line` and the code `file:line`.
- Finding IDs never change.
- Write only under `docs/doc-drift/`, and save every file with a `.md` extension.
- No commit, push or install. Do not edit any file outside `docs/doc-drift/`. Running Python to
  test is allowed; writing files with Python is not.
- Never invent output, line numbers or behaviour. If something cannot be run, record the exact
  error and mark the finding not verified.
- Re-read a file I wrote before using it.

## Decisions made so far

- **Docstrings count as docs.** They are treated as user-facing documentation, because
  `docs/dev/code_reference/os_version.md:3` renders them (`::: netutils.os_version`). F1 relies
  on this.
- **Print-format differences are rated Wrong output (F2, F6).** The page shows output that is
  different from what the REPL prints, and a doctest of the page fails. Each finding notes that
  the values themselves are equal.
- **Simulated missing dependencies do not change a rating (F7, F14).** In this container,
  `crypt`, `legacycrypt` and `jsonschema` are all importable. Hiding them inside the Python
  process shows how the code behaves without them, but those runs are recorded only as
  supporting evidence. Because the examples work here, both findings are Withdrawn.
- **Coverage gaps and wording are Withdrawn (F3, F4, F5, F15, F16, F17).** Where the page leaves
  something out, uses an analogy, or makes no claim, I withdrew the finding and kept it as an
  open question.
- **The ACL Inherit Example is not drift.** The page's doctest reports 2 `NameError` failures
  there. The cause is that the class block on doc lines 233-277 has no `>>>` prompts, so
  doctest never defines it. Run by hand, the example prints exactly doc lines 295-300.
- **Environment used:** Python 3.12.16, with snippets run as `python - <<'EOF' ... EOF`. No
  files were written and nothing was installed. `git status --short` shows only
  `docs/doc-drift/findings.md` modified.

## Current contents of `docs/doc-drift/findings.md`

**Header:** the phase status, scope, the Phase 2 rating scale, the environment, a note on the
simulated runs, and the rating counts table.

**Baseline section:** the page examples run as written, with these doctest results:
- `lib_use_cases_os_version.md`: failed=2, attempted=3
- `lib_use_cases.md`: failed=1, attempted=10
- `lib_use_cases_acl.md`: failed=2, attempted=12

**Findings:** each entry has the doc and code locations, what the page says, what the code
does, and the commands run with their output.

| ID | Page | Current rating | Short description |
|---|---|---|---|
| F1 | os_version | Wrong output | The docstring's `"Juniper"`/`"JunOS"` casing falls back to the default parser (`{'major': '12', 'minor': '4', 'vendor_metadata': False}`) |
| F2 | os_version | Wrong output (format only) | The page shows a multi-line dict with double quotes; Python prints a one-line repr with single quotes |
| F3 | os_version | Withdrawn | The default parser is SemVer, and its keys vary by input; the page example matches |
| F4 | os_version | Withdrawn | The page covers only `version_metadata`; there are 3 other public functions (coverage gap) |
| F5 | lib_use_cases | Withdrawn | The groupings list omits ACL and Running Config, and only 6 of 16 mapper libraries are named (incomplete, not wrong) |
| F6 | lib_use_cases | Wrong output (format only) | The `vlanlist_to_config` list is shown with double quotes; Python prints single quotes |
| F7 | lib_use_cases | Withdrawn | The `compare_cisco_type5` example works here; `ImportError` appears only when `crypt` and `legacycrypt` are hidden |
| F8 | acl | Wrong output | The page says `validate` finds `process_*`; only `validate_*` runs |
| F9 | acl | Breaks | `ACLRule(base).process()` raises `AttributeError: 'ACLRule' object has no attribute 'process'` |
| F10 | acl | Wrong output | `match_details` keys: `match_rule` is in both lists, there is an undocumented `match_rule_product`, and the data is processed, not original |
| F11 | acl | Breaks | `ACLRules.match(ACLRule(base))` raises `AttributeError: 'ACLRule' object has no attribute 'get'` |
| F12 | acl | Breaks | `dst_port_process = False` raises `TypeError: 'NoneType' object is not iterable` |
| F13 | acl | Wrong output | `tcp/https` becomes `['6/443']`, not `80/443`; the result schema check runs before the Cartesian product |
| F14 | acl | Withdrawn | The schema check works with `jsonschema` installed; the dict-only fallback shows up only when forced |
| F15 | acl | Withdrawn | `match_*` methods are found via `dir()`; the described behaviour holds, and the `KeyError` only occurs in a case the page doesn't describe |
| F16 | acl | Withdrawn | The matrix returns `allow`/`notify`/`deny`; the page's "deny, review, approve" is an analogy |
| F17 | acl | Withdrawn | `validate` results are discarded during load; the page makes no claim that they are kept |

**Counts:** Breaks 3, Wrong output 6, Withdrawn 8. Total 17.

## Unresolved questions (for a maintainer)

1. **F2:** Is the pretty-printed output on the OS version page intended? If so, should the
   block drop the `>>>` prompts or use `pprint`?
2. **F3:** Should the page describe the default parser as SemVer-based and list the keys it can
   return, including `Error`?
3. **F4:** Should the OS version page cover `get_upgrade_path`, `compare_version_loose` and
   `compare_version_strict`, or should its title and intro say it covers parsing only?
4. **F5:** Should the groupings list add ACL and Running Config, and should line 22 name all the
   mapper libraries?
5. **F7:** Should the page note that the type 5 functions need `crypt` or
   `netutils[optionals]` / `legacycrypt`? I did not test on a Python version without `crypt`,
   and the repository does not say which versions those are.
6. **F10:** Is `existing_rule_product` in `rules_unmatched` only the last product the loop
   compared? I found this by reading `netutils/acl.py:455`, but my test had only one existing
   product, so it is not shown by running.
7. **F11:** Is a dict the intended input to `ACLRules.match` and `match_details`? If so, the
   prose, docstring and type hint should say so.
8. **F12:** When `dst_port_process` is off, should the code keep the original `dst_port` or
   drop it?
9. **F14:** Should the page say that schema checking needs the `jsonschema` extra, and that
   without it the code only checks that the data is a dict?
10. **F15:** Should the page warn that a `match_*` method for a name outside `attrs` raises
    `KeyError`?
11. **F16:** Should the page name the built-in matrix actions (`allow`, `notify`, `deny`)?
12. **F17:** Should the page say that a `validate_*` method must raise an error to stop loading,
    or should `load_data` keep the results?

## Next planned action

None is defined yet. Phase 2 is finished, and the next step is to wait for you to start the
next phase and state its goal and rules. The system prompt mentions a possible
`docs/doc-drift/fix-plan.md`, but nobody has asked for it, so I have not created it.
