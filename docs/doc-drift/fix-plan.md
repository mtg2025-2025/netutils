# Doc drift fix plan

## How this plan was built

- **Source:** I ranked only from `docs/doc-drift/findings.md` as it stands after Phase 2
  (Verify). I re-read it at the start of Phase 3.
- **Scale:** The Phase 2 scale is still in force: Breaks / Wrong output / Withdrawn.
- **Order:**
  - All **Breaks** come before all **Wrong output**.
  - **Withdrawn** findings are left out: F3, F4, F5, F7, F14, F15, F16, F17. Their open questions
    are still recorded in `findings.md`.
- **Order inside each tier:** This is my judgement, not something `findings.md` states. I ranked
  by how likely a reader who follows the page is to hit the problem, and how quietly it fails.
  Silent wrong results rank above print-format differences.
- **What each fix is:** a proposed doc change for a maintainer to review. Where `findings.md`
  records a maintainer question, the fix depends on the answer, and the entry says so.

## Summary

| Rank | ID | Rating | Doc location | Fix in one line |
|---|---|---|---|---|
| 1 | F11 | Breaks | `docs/user/lib_use_cases_acl.md:174` | Say that `ACLRules.match` takes rule data (a dict), not an `ACLRule` object |
| 2 | F9 | Breaks | `docs/user/lib_use_cases_acl.md:60`, `:7` | Remove the non-existent `process` method; describe `load_data` instead |
| 3 | F12 | Breaks | `docs/user/lib_use_cases_acl.md:109` | Settle the `dst_port_process = False` behaviour, then document it |
| 4 | F8 | Wrong output | `docs/user/lib_use_cases_acl.md:64` | Change `f"process_*` to `f"validate_*` |
| 5 | F1 | Wrong output | `docs/user/lib_use_cases_os_version.md:11`, `:13` | State that vendor/OS names are lowercase (`"juniper"`, `"junos"`) |
| 6 | F10 | Wrong output | `docs/user/lib_use_cases_acl.md:159-164` | Correct the `match_details` key list |
| 7 | F13 | Wrong output | `docs/user/lib_use_cases_acl.md:85` | Change `80/443` to `6/443`; fix the order of steps |
| 8 | F2 | Wrong output | `docs/user/lib_use_cases_os_version.md:19-23`, `:25-40` | Show the real REPL output format |
| 9 | F6 | Wrong output | `docs/user/lib_use_cases.md:45-46` | Use single quotes in the VLAN list output |

There are 9 fixes: 3 Breaks and 6 Wrong output.

---

## Breaks

### 1. F11: `ACLRules.match` needs a dict, not an `ACLRule` object

- **Doc location:** `docs/user/lib_use_cases_acl.md:174`
- **Code location:** `netutils/acl.py:509-521` (`:519`); type hint and docstring at `:509`,
  `:513`
- **Proven by:** `ACLRules([base]).match(ACLRule(base))` raised
  `AttributeError: 'ACLRule' object has no attribute 'get'`. Passing `dict(base)` returned
  `permit`.
- **Proposed fix:** Reword line 174 to say that `ACLRules` tests against a single rule given as
  **rule data** (a dict, as in the Simple Example at doc lines 205-213), which it wraps in
  `ACLRule` itself.
- **Depends on:** the maintainer question in `findings.md`, "Is a dict the intended input?". If
  it is, the type hint and docstring at `netutils/acl.py:509`, `:513` also say `ACLRule` and
  would need the same correction. That is a code change, outside this doc plan.
- **Why rank 1:** `ACLRules` is the page's main use case (doc lines 168-227). A reader who
  follows the prose gets an error straight away.

### 2. F9: The page names a `process` method that does not exist

- **Doc location:** `docs/user/lib_use_cases_acl.md:60` (also the pattern on `:7`)
- **Code location:** `netutils/acl.py:203-215` (the `process_{attr}` lookup at `:209-210` is
  inside `load_data`)
- **Proven by:** `hasattr(ACLRule, "process")` returned `False`.
  `ACLRule(base).process()` raised `AttributeError: 'ACLRule' object has no attribute 'process'`.
- **Proposed fix:** On line 60, replace "The methods `process` and `match`" with wording that
  says `load_data` (called from `__init__`) looks for `process_{attr}` methods, and that
  `match_details` looks for `match_{attr}` methods. The page already describes `load_data`
  correctly at doc lines 103-107, and line 60 could point there.
- **Why rank 2:** The page names a method explicitly, so calling it is a natural thing to try.
  It fails at once with a clear error, though, which is why it ranks below F11.

### 3. F12: Setting `dst_port_process = False` makes loading fail

- **Doc location:** `docs/user/lib_use_cases_acl.md:109`
- **Code location:** `netutils/acl.py:259-260`, `:211-214`, `:132-136`
- **Proven by:** `class NoPort(ACLRule): dst_port_process = False`, then `NoPort(base)` raised
  `TypeError: 'NoneType' object is not iterable`. A rule without `dst_port` loaded normally.
- **Proposed fix:** This cannot be fixed in the docs alone until the maintainer answers the
  question in `findings.md`: "When the setting is off, should the code keep the original
  `dst_port` or drop it?"
  - **If the code is fixed:** line 109 needs only to state the chosen behaviour.
  - **If the code is not fixed:** line 109 should warn that setting `dst_port_process = False`
    currently raises `TypeError` for any rule with a `dst_port`, and that it should not be
    presented as a working switch.
- **Why rank 3:** A reader hits this only after deciding to change a setting, which is less
  likely than F11 or F9. The fix also needs a decision first.

---

## Wrong output

### 4. F8: The page says `validate` finds `process_*` methods

- **Doc location:** `docs/user/lib_use_cases_acl.md:64`
- **Code location:** `netutils/acl.py:238` (`if name.startswith("validate_"):`)
- **Proven by:** I defined a subclass with both `process_check` and `validate_check`. Calling
  `validate()` ran only `validate_check`: `[{'from': 'validate_check'}]`.
- **Proposed fix:** On line 64, change "any method that follows `f"process_*` pattern" to
  "any method that follows the `f"validate_*` pattern". This matches line 6 and the example
  later on line 64 (`validate_ip_in_network`).
- **Why rank 4:** A check named the way line 64 says is silently never run as a validation. No
  error tells the reader anything is wrong.

### 5. F1: Vendor and OS names must be lowercase

- **Doc location:** `docs/user/lib_use_cases_os_version.md:11`, `:13`. Also the rendered
  docstring at `netutils/os_version.py:296-297`, shown through
  `docs/dev/code_reference/os_version.md:3`.
- **Code location:** `netutils/os_version.py:286-287`, `:311-320`
- **Proven by:** `version_metadata("Juniper", "JunOS", "12.4R")` returned
  `{'major': '12', 'minor': '4', 'vendor_metadata': False}` instead of the JunOS fields.
- **Proposed fix:**
  - On the page (near lines 8-13), state that the `vendor` and `os_type` arguments are
    case-sensitive and must be `"juniper"` and `"junos"` to use the JunOS parser. Also state
    that any other value quietly falls back to the default parser (`vendor_metadata: False`).
  - In the docstring examples at `netutils/os_version.py:296-297`, change `"Juniper"` /
    `"JunOS"` to `"juniper"` / `"junos"`. That is a source edit, outside this doc plan, but it
    changes what the rendered API page shows.
- **Why rank 5:** The page's own example works. But the docstring's casing quietly drops every
  JunOS field, so the result is wrong without any error.

### 6. F10: The `match_details` key list is wrong

- **Doc location:** `docs/user/lib_use_cases_acl.md:159-164`
- **Code location:** `netutils/acl.py:454-464`; docstring `:418`
- **Proven by:** `rules_matched` keys were
  `['existing_rule', 'existing_rule_product', 'match_rule', 'match_rule_product']`.
  `rules_unmatched` keys were `['existing_rule', 'existing_rule_product', 'match_rule']`.
  `existing_rule` and `match_rule` held processed data (`'dst_port': ['6/80']`).
- **Proposed fix:**
  - Remove "only shown in `rules_matched` root key" from `match_rule` (line 164).
  - Add `match_rule_product` (the expanded product of the tested rule) and say it appears only
    in `rules_matched`.
  - Say that `existing_rule` and `match_rule` are the **processed** rules (for example,
    `dst_port` already converted to `6/80`), not the original input (lines 163-164).
  - The docstring at `netutils/acl.py:418` reads "`rules_matched` and `rules_matched`". It
    should say `rules_matched` and `rules_unmatched`. That is a source edit, outside this doc
    plan.
- **Not included:** The meaning of `existing_rule_product` inside `rules_unmatched` is not
  proven (see `findings.md`, F10, "Not shown by this run"). Line 162 should not be reworded on
  that point until it is verified.
- **Why rank 6:** Code written from this description looks for the wrong keys. This affects
  readers who use the verbose API, which is fewer readers than F8 and F1.

### 7. F13: `tcp/https` becomes `6/443`, and the order of steps is wrong

- **Doc location:** `docs/user/lib_use_cases_acl.md:85`
- **Code location:** `netutils/acl.py:281`, `:216-218`
- **Proven by:** `processed["dst_port"]` for `tcp/https` was `['6/443']`. The recorded call
  order was `['result_data_check', 'validate(expanded_rules exists=False)']`.
- **Proposed fix:**
  - Change "convert tcp/https -> 80/443" to "convert tcp/https -> 6/443".
  - Reorder the sentence so the result schema check comes before validation and the Cartesian
    product. That matches doc lines 103-118, which already have the correct order.
- **Why rank 7:** This is a wrong value in a prose example. Nothing fails, but it sets the wrong
  expectation for the format of `dst_port`.

### 8. F2: The OS version output is shown in a format the REPL does not print

- **Doc location:** `docs/user/lib_use_cases_os_version.md:19-23`, `:25-40`
- **Code location:** `netutils/os_version.py:292-322` (doctests at `:306`, `:308`)
- **Proven by:** The doctest of the page failed with `TestResults(failed=2, attempted=3)`. It
  expected a multi-line double-quoted dict and got
  `{'major': '15', 'minor': '5', 'vendor_metadata': False}`. The values are equal.
- **Proposed fix:** It depends on the maintainer question in `findings.md`: "Is the
  pretty-printed form intended?"
  - **If not:** replace both outputs with the one-line repr from the docstrings at
    `netutils/os_version.py:306`, `:308`.
  - **If it is:** keep the layout but drop the `>>>` prompts, or show it with `pprint`.
- **Why rank 8:** This is a print-format difference only. Readers get the right data.

### 9. F6: The VLAN list output uses double quotes

- **Doc location:** `docs/user/lib_use_cases.md:45-46`
- **Code location:** `netutils/vlan.py:9-102` (doctest at `:30-31`)
- **Proven by:** The doctest of the page failed with `TestResults(failed=1, attempted=10)`.
  It expected the list in double quotes and got
  `['1-3,5,6,1000,1002,1004,1006,1008,1010,1012,1014', '1016,1018']`. The list equals the
  page's.
- **Proposed fix:** Change line 46 to
  `['1-3,5,6,1000,1002,1004,1006,1008,1010,1012,1014', '1016,1018']`.
- **Why rank 9:** This is a print-format difference only, in a one-line output that is easy to
  fix. It ranks just below F2 because it affects a single line rather than two multi-line
  blocks.

---

## Not in this plan (Withdrawn)

F3, F4, F5, F7, F14, F15, F16 and F17 are rated Withdrawn in `findings.md`, so they are left out
of this plan. Their open questions stay in `findings.md` and in `summary-1.md`.
