# Doc drift findings

## Status

- **Current phase:** Phase 2 (Verify). Phase 1 (Compare: read only, High/Medium/Low) is complete.
  Its severity ratings are **retired** and replaced below. The finding IDs and the doc/code
  locations are unchanged from Phase 1.
- **Scope:** `docs/user/lib_use_cases_os_version.md` (F1-F4), `docs/user/lib_use_cases.md`
  (F5-F7) and `docs/user/lib_use_cases_acl.md` (F8-F17).
- **Rating scale (Phase 2):** A finding counts only if running code proves it.
  - **Breaks:** the example or snippet raises an error where the page says it works.
  - **Wrong output:** it runs, but gives a different result from what the page says.
  - **Withdrawn:** the code behaves as the page says. The reason is given, and the finding stays
    in this file.
- **Environment:** I ran everything in this container from `/workspace` with Python 3.12.16
  (`python -V`), using `python - <<'EOF' ... EOF`. No files were written, and nothing was
  installed.
  - `crypt` is importable: `netutils.password.HAS_CRYPT` is True, from
    `/usr/local/lib/python3.12/crypt.py`.
  - `legacycrypt` is importable: `python -c "import legacycrypt"` printed nothing.
  - `jsonschema` is importable: `netutils.acl.HAS_JSON_SCHEMA` is True.
- **"Simulated" runs:** For F7 and F14, I also hid an optional dependency inside the Python
  process, using `sys.modules[...] = None` or by setting `HAS_JSON_SCHEMA = False`. This shows
  what the code does on a system without that dependency. These runs do not change the
  rating, because the examples work in this container.
- **The API reference renders docstrings:** `docs/dev/code_reference/os_version.md:3`
  contains `::: netutils.os_version`, so docstrings are user-facing docs as well.

## Rating counts

| Rating | Count | IDs |
|---|---|---|
| Breaks | 3 | F9, F11, F12 |
| Wrong output | 6 | F1, F2, F6, F8, F10, F13 |
| Withdrawn | 8 | F3, F4, F5, F7, F14, F15, F16, F17 |

## Page examples run as written (baseline)

I ran these with `doctest.testfile(<page>, module_relative=False)`, plus the manual runs noted
below.

- **`lib_use_cases_os_version.md`:** `TestResults(failed=2, attempted=3)`. Both failures are
  the print format only (F2). The returned values equal what the page shows.
- **`lib_use_cases.md`:** `TestResults(failed=1, attempted=10)`. The one failure is the VLAN
  list's print format (F6). The `compare_cisco_type5` example (`True`, `False`) and the
  `canonical_interface_name` example (`'GigabitEthernet1/0/1'`, `'Ethernet1'`) pass.
- **`lib_use_cases_acl.md`:** `TestResults(failed=2, attempted=12)`.
  - The `_cartesian_product` example (doc lines 30-50) passes.
  - The Simple Example (doc lines 185-227) passes: it returns `'permit'` and `'deny'`.
  - The 2 failures are a test-setup issue, not drift. The class on doc lines 233-277 is a plain
    code block (no `>>>`), so doctest never defines it:
    `NameError: name 'ExpandAddrGroups' is not defined`. When I defined the class exactly as
    written and ran doc lines 283-293, it printed the 6 rows on doc lines 295-300 exactly.

---

## Page: `docs/user/lib_use_cases_os_version.md`

### F1: Vendor and OS names are matched case-sensitively; the docstring's own example casing gives the default parser

- **Rating:** Wrong output
- **Doc location:** `docs/user/lib_use_cases_os_version.md:11`, `:13` ("Juniper JunOS").
  Also the docstring at `netutils/os_version.py:296-297`, which is rendered through
  `docs/dev/code_reference/os_version.md:3`.
- **Code location:** `netutils/os_version.py:286-287`, `:311-320`
- **What the doc says:** The page presents a "Juniper JunOS" parser that returns JunOS fields
  (`isfrs`, `type`, `service`, ...; doc lines 24-40). The docstring gives the arguments as
  `vendor (str): Vendor name (Ex: "Juniper")` and `os_type (str): OS Type (Ex: "JunOS")`.
- **What the code does:** It matches only the exact lowercase keys `"juniper"` / `"junos"`.
  With the docstring's casing, it quietly uses the default parser and returns no JunOS fields.
- **Evidence (source):**
  ```python
  286    "juniper": {
  287        "junos": _juniper_junos_version_metadata,
  311    if vendor in version_metadata_parsers:
  ...
  318    else:
  319        parsed_version = version_metadata_parsers["default"](version)  # type:ignore
  ```
- **Evidence (run):**
  ```python
  from netutils.os_version import version_metadata
  version_metadata("juniper", "junos", "12.4R")   # page example
  version_metadata("Juniper", "JunOS", "12.4R")   # docstring casing
  version_metadata("Juniper", "junos", "12.4R")
  ```
  Output:
  ```
  {'isservice': False, 'ismaintenance': False, 'isfrs': True, 'isspecial': False, 'service': None, 'service_build': None, 'service_respin': None, 'main': '12', 'minor': '4', 'type': 'R', 'build': None, 'major': '12', 'patch': None, 'vendor_metadata': True}
  {'major': '12', 'minor': '4', 'vendor_metadata': False}
  {'major': '12', 'minor': '4', 'vendor_metadata': False}
  ```
- **Note:** The page's own example (lowercase) works. The wrong output happens when the
  arguments are written the way the docstring and the prose write them.

---

### F2: The example output is not what the Python REPL prints

- **Rating:** Wrong output (print format only; the values are equal)
- **Doc location:** `docs/user/lib_use_cases_os_version.md:19-23`, `:25-40`
- **Code location:** `netutils/os_version.py:292-322`. The docstring doctests at `:306`, `:308`
  show the real format.
- **What the doc says:** It shows a multi-line dictionary with double-quoted keys and trailing
  commas after `>>>` prompts.
- **What the code does:** It returns a `dict`. The REPL prints its `repr` on one line with
  single quotes.
- **Evidence (run):** `doctest.testfile("docs/user/lib_use_cases_os_version.md", module_relative=False)`
  ```
  File "docs/user/lib_use_cases_os_version.md", line 18, in lib_use_cases_os_version.md
  Failed example:
      version_metadata("Cisco", "IOS", "15.5")
  Expected:
      {
          "major": "15",
          "minor": "5",
          "vendor_metadata": False,
      }
  Got:
      {'major': '15', 'minor': '5', 'vendor_metadata': False}
  ...
  TestResults(failed=2, attempted=3)
  ```
  The second failure is the JunOS call (line 24), and it differs in the same way. The values
  of both calls equal the page (see the F1 run).
- **Maintainer question:** Is the pretty-printed form intended? If so, should the block drop the
  `>>>` prompts or use `pprint`?

---

### F3: The default parser uses SemVer, not "the standards of the vendor", and its keys depend on the input

- **Rating:** Withdrawn
- **Doc location:** `docs/user/lib_use_cases_os_version.md:6`, `:10`, `:18-23`
- **Code location:** `netutils/os_version.py:222-281`
- **What the doc says:** "deconstructs that value into the standards of the vendor". The page
  lists a "Default Parser" with one 2-part example.
- **What the code does (run):**
  ```python
  version_metadata("Cisco", "IOS", "15.5")
  version_metadata("Cisco", "IOS", "15.5.1")
  version_metadata("Cisco", "IOS", "abc")
  ```
  Output:
  ```
  {'major': '15', 'minor': '5', 'vendor_metadata': False}
  {'major': '15', 'minor': '5', 'patch': '1', 'prerelease': None, 'buildmetadata': None, 'vendor_metadata': False}
  {'Error': 'Unable to evaluate the version number entered.', 'vendor_metadata': False}
  ```
- **Reason withdrawn:** The page's example returns exactly the values shown. The page makes no
  claim about 3-part or unparseable versions, so the extra keys and the `Error` key do not
  contradict it. The "standards of the vendor" wording is too vague for a run to disprove.
- **Open question (documentation gap, not proven drift):** Should the page describe the default
  parser as SemVer-based and list the keys it can return, including `Error`?

---

### F4: The page title covers all OS version tools, but only `version_metadata` is documented

- **Rating:** Withdrawn
- **Doc location:** `docs/user/lib_use_cases_os_version.md:1-3`
- **Code location:** `netutils/os_version.py:9` (`get_upgrade_path`), `:78`
  (`compare_version_loose`), `:107` (`compare_version_strict`)
- **What the code does (run):** I listed the public callables defined in `netutils.os_version`:
  ```
  ['compare_version_loose', 'compare_version_strict', 'get_upgrade_path', 'version_metadata']
  ```
- **Reason withdrawn:** Nothing on the page is contradicted by running code. Three functions are
  simply not covered, which is a gap in coverage, not drift.
- **Open question:** Should this page cover all four public functions, or should the title and
  intro say it covers version parsing only? (`docs/user/lib_upgrade_paths.md` covers only the
  `UPGRADE_PATHS` rules.)

---

## Page: `docs/user/lib_use_cases.md`

### F5: The "Function Groupings" list leaves out some modules, and the Library Mapper line names only some libraries

- **Rating:** Withdrawn
- **Doc location:** `docs/user/lib_use_cases.md:7-32`, especially `:22`
- **Code location:** `netutils/acl.py:151`, `:487`; `netutils/running_config.py:6`;
  `netutils/lib_mapper.py:7-553`, `:803`
- **What the code does (run):**
  ```python
  import netutils.acl, netutils.running_config
  from netutils.lib_mapper import NAME_TO_LIB_MAPPER
  ```
  Output:
  ```
  acl classes: <class 'netutils.acl.ACLRule'> <class 'netutils.acl.ACLRules'>
  get_running_config_command('cisco_ios'): show running-config
  NAME_TO_LIB_MAPPER keys: ['aerleon', 'ansible', 'capirca', 'dna_center', 'forward_networks', 'hier_config', 'librenms', 'napalm', 'ncclient', 'netmiko', 'netutils_parser', 'nist', 'ntc_templates', 'pyats', 'pyntc', 'scrapli']
  ```
- **Reason withdrawn:** Every grouping the page lists exists, and all six libraries named on
  line 22 are among the mapper keys. The run shows more than the page lists (ACL, Running
  Config, 10 more mapper libraries), but the page does not claim its list is complete. So this
  is incompleteness, not a behaviour mismatch.
- **Open question:** Should the list add ACL and Running Config, and should line 22 name all the
  mapper libraries?

---

### F6: The `vlanlist_to_config` output is not what the Python REPL prints

- **Rating:** Wrong output (print format only; the values are equal)
- **Doc location:** `docs/user/lib_use_cases.md:45-46`
- **Code location:** `netutils/vlan.py:9-102`. The docstring doctest at `:30-31` shows the real
  format.
- **What the doc says:** `["1-3,5,6,1000,1002,1004,1006,1008,1010,1012,1014", "1016,1018"]`
- **Evidence (run):** `doctest.testfile("docs/user/lib_use_cases.md", module_relative=False)`
  ```
  File "docs/user/lib_use_cases.md", line 45, in lib_use_cases.md
  Failed example:
      vlan_cfg
  Expected:
      ["1-3,5,6,1000,1002,1004,1006,1008,1010,1012,1014", "1016,1018"]
  Got:
      ['1-3,5,6,1000,1002,1004,1006,1008,1010,1012,1014', '1016,1018']
  ...
  TestResults(failed=1, attempted=10)
  ```
  A direct comparison, `vlan_cfg == [<doc list>]`, gave `True`. The printed `switchport` lines
  (doc lines 54-55) matched exactly.

---

### F7: The `compare_cisco_type5` example needs `crypt` or the optional `legacycrypt` package

- **Rating:** Withdrawn
- **Doc location:** `docs/user/lib_use_cases.md:59-69`
- **Code location:** `netutils/password.py:20-31`, `:150-152`, `:258-263`; `pyproject.toml:33`,
  `:39`, `:47`
- **What the code does (run, as written):**
  ```python
  from netutils.password import compare_cisco_type5
  compare_cisco_type5("cisco","$1$nTc1$Z28sUTcWfXlvVe2x.3XAa.")
  compare_cisco_type5("not_cisco","$1$nTc1$Z28sUTcWfXlvVe2x.3XAa.")
  ```
  Output: `True`, then `False`. This is exactly what the page shows. The doctest of the page also
  passes for these lines.
- **Simulated (does not affect the rating):** I ran
  `sys.modules["crypt"] = None; sys.modules["legacycrypt"] = None` before the import:
  ```
  HAS_CRYPT: False
  ImportError: Your version of Python does not have crypt support built in. Please install legacycrypt, such as `pip install legacycrypt` when adding to your install or `pip install netutils[legacycrypt]` when installing fresh.
  ```
- **Reason withdrawn:** In this container (Python 3.12, with `crypt` and `legacycrypt`
  available), the example works as the page says. The `ImportError` appears only when I hide
  both modules on purpose. I did not test on a Python version that does not ship `crypt`, and
  the repository does not say which versions those are.
- **Open question:** Should the page note that the type 5 functions need `crypt` or
  `netutils[optionals]` / `legacycrypt`?

---

## Page: `docs/user/lib_use_cases_acl.md`

### F8: The page says `validate` looks for `process_*` methods, but the code runs only `validate_*`

- **Rating:** Wrong output
- **Doc location:** `docs/user/lib_use_cases_acl.md:64`
- **Code location:** `netutils/acl.py:230-246` (`:238`: `if name.startswith("validate_"):`)
- **What the doc says:** "the `validate` method will dynamically find any method that follows
  `f"process_*` pattern."
- **Evidence (run):**
  ```python
  class V(ACLRule):
      def process_check(self): calls.append("process_check"); return {"from": "process_check"}
      def validate_check(self): calls.append("validate_check"); return {"from": "validate_check"}
  r = V(base); calls.clear()
  r.validate()
  ```
  Output:
  ```
  validate() returned: [{'from': 'validate_check'}] | methods called: ['validate_check']
  ```
  The `process_check` method was not run by `validate`. (`base` is
  `dict(name="r", src_ip="10.1.1.1", dst_ip="10.2.2.2", dst_port="tcp/www-http", action="permit")`
  in all ACL snippets.)

---

### F9: The page names a `process` method that does not exist

- **Rating:** Breaks
- **Doc location:** `docs/user/lib_use_cases_acl.md:60` (also the pattern on `:7`)
- **Code location:** `netutils/acl.py:203-215`. The `process_{attr}` lookup is inside
  `load_data` (`:209-210`). `class ACLRule` (`:151-484`) has no `process` method.
- **What the doc says:** "The methods `process` and `match` both follow this pattern. As an
  example, the `process` method will dynamically find any method that follows
  `f"process_{attr}` pattern."
- **Evidence (run):**
  ```python
  hasattr(ACLRule, "process")
  ACLRule(base).process()
  ```
  Output:
  ```
  hasattr(ACLRule, 'process'): False
  AttributeError: 'ACLRule' object has no attribute 'process'
  ```

---

### F10: The description of the `match_details` result keys is wrong

- **Rating:** Wrong output
- **Doc location:** `docs/user/lib_use_cases_acl.md:159-164`
- **Code location:** `netutils/acl.py:454-464`; docstring `:418`
- **What the doc says:**
  - `existing_rule`: "The full original rule (not expanded_rule) that existed."
  - `match_rule`: "The full original rule that tested against, only shown in `rules_matched`
    root key."
  - The page lists no `match_rule_product` key.
- **Evidence (run):** The existing rule had `src_ip="10.0.0.0/8"`. The tested rule had
  `src_ip=["10.1.1.1", "192.168.1.1"]`. Both had `dst_port="tcp/www-http"`.
  ```
  rules_matched keys: ['existing_rule', 'existing_rule_product', 'match_rule', 'match_rule_product']
     existing_rule: {'name': 'e', 'src_ip': '10.0.0.0/8', 'dst_ip': '10.2.2.2', 'dst_port': ['6/80'], 'action': 'permit'} | match_rule: {'name': 'm', 'src_ip': ['10.1.1.1', '192.168.1.1'], 'dst_ip': '10.2.2.2', 'dst_port': ['6/80'], 'action': 'permit'} | ...
  rules_unmatched keys: ['existing_rule', 'existing_rule_product', 'match_rule']
  docstring: ['A dictionary with root keys of `rules_matched` and `rules_matched`.']
  ```
  - `match_rule` is in `rules_unmatched` too, not only in `rules_matched`.
  - `rules_matched` has an extra key, `match_rule_product`, which the page does not mention.
  - `existing_rule` and `match_rule` hold the processed data (`'dst_port': ['6/80']`), not the
    original input (`'tcp/www-http'`).
  - The docstring names `rules_matched` twice and does not mention `rules_unmatched`.
- **Not shown by this run:** Phase 1 said, from reading `:455`, that `existing_rule_product` in
  `rules_unmatched` is just the last product the loop compared. This run had only one existing
  product, so it neither proves nor disproves that point. It stays a source-reading
  observation.

---

### F11: The page says `ACLRules` tests against an `ACLRule` object, but `match` needs a plain dict

- **Rating:** Breaks
- **Doc location:** `docs/user/lib_use_cases_acl.md:174`
- **Code location:** `netutils/acl.py:509-521` (`:519`: `if item.match(self.class_obj(rule)):`),
  `:523-534`, `:207`
- **What the doc says:** "Allows you to match the multiple `ACLRule` objects, and test against a
  single `ACLRule` object." The type hint and docstring at `:509`, `:513` also say `ACLRule`.
- **Evidence (run):**
  ```python
  rules = ACLRules([base])
  rules.match(dict(base))
  rules.match(ACLRule(base))
  ```
  Output:
  ```
  dict -> permit
  ACLRule -> AttributeError: 'ACLRule' object has no attribute 'get'
  ```
- **Maintainer question:** Is a dict the intended input? If so, the prose, docstring and type
  hint should say so.

---

### F12: Setting `dst_port_process = False` makes loading fail

- **Rating:** Breaks
- **Doc location:** `docs/user/lib_use_cases_acl.md:109`
- **Code location:** `netutils/acl.py:259-260` (returns `None`), `:211-214` (stores the
  `None`), `:132-136` (`itertools.product` over `None`)
- **What the doc says:** "The `process_dst_port` method ... is enabled by default but controlled
  with the `dst_port_process` attribute."
- **Evidence (run):**
  ```python
  class NoPort(ACLRule): dst_port_process = False
  NoPort(base).expanded_rules
  NoPort(dict(name="r", src_ip="10.1.1.1", dst_ip="10.2.2.2", action="permit")).expanded_rules
  ```
  Output:
  ```
  TypeError: 'NoneType' object is not iterable
  without dst_port: [{'name': 'r', 'src_ip': '10.1.1.1', 'dst_ip': '10.2.2.2', 'action': 'permit'}]
  ```
  Turning the setting off makes any rule that has a `dst_port` fail to load.
- **Maintainer question:** When the setting is off, should the code keep the original `dst_port`
  or drop it?

---

### F13: `tcp/https` becomes `6/443`, not `80/443`, and the summary lists the steps in a different order

- **Rating:** Wrong output
- **Doc location:** `docs/user/lib_use_cases_acl.md:85`
- **Code location:** `netutils/acl.py:264-281` (`:281`: `output.append(f"{protocol}/{port}")`),
  `:216-218`
- **What the doc says:** "allows you to process data (e.g. convert tcp/https -> 80/443), expand
  data, determine Cartesian product ..., and verifies schema of result data."
- **Evidence (run):**
  ```python
  ACLRule(dict(name="r", src_ip="10.1.1.1", dst_ip="10.2.2.2", dst_port="tcp/https", action="permit")).processed["dst_port"]
  ```
  Output: `['6/443']`

  I then overrode `result_data_check` and `validate` to record the order they are called in:
  ```
  order: ['result_data_check', 'validate(expanded_rules exists=False)']
  ```
  The result schema check runs before the Cartesian product, not after it as line 85 says. (Doc
  lines 103-118 give the correct order.)

---

### F14: JSON schema checks are off by default and depend on an optional package

- **Rating:** Withdrawn
- **Doc location:** `docs/user/lib_use_cases_acl.md:77`, `:105-106`
- **Code location:** `netutils/acl.py:10-15`, `:140-148`, `:158`; `pyproject.toml:38`
- **What the code does (run):**
  ```
  HAS_JSON_SCHEMA: True | input_data_verify default: False | result_data_verify default: False
  with jsonschema -> ValidationError: 'not-an-ip' is not valid under any of the given schemas
  ```
  (I used `class In(ACLRule): input_data_verify = True`, with `src_ip="not-an-ip"`.)
- **Simulated (does not affect the rating):** With `acl.HAS_JSON_SCHEMA = False`, the same data
  was accepted: `HAS_JSON_SCHEMA forced False -> accepted src_ip='not-an-ip'`.
- **Reason withdrawn:** In this container, turning on `input_data_verify` does check the JSON
  schema, as the page says. The page does not state a default for input verification, so
  `False` does not contradict it. The weaker check without `jsonschema` is real in the code
  (`:146-148`), but it appears only when I switch it on artificially.
- **Open question:** Should the page say that schema checking needs the `jsonschema` extra, and
  that without it the code only checks that the data is a dict?

---

### F15: `match_{attr}` methods are found with `dir()`, not by looping over `self.attrs`

- **Rating:** Withdrawn
- **Doc location:** `docs/user/lib_use_cases_acl.md:154`, `:156-157`
- **Code location:** `netutils/acl.py:420-427`, `:154`, `:399`, `:441-442`
- **What the code does (run):**
  ```
  attrs: ['name', 'src_ip', 'src_zone', 'dst_ip', 'dst_port', 'dst_zone', 'action']
  match_* methods: ['match_action', 'match_details', 'match_dst_ip', 'match_dst_port', 'match_dst_zone', 'match_src_ip', 'match_src_zone']
  match without src_zone in data: True | match_src_zone called: []
  match_foo not in attrs -> KeyError: 'foo'
  ```
- **Reason withdrawn:** For everything the page describes, the code behaves as the page says:
  - Custom `match_{attr}` methods for attributes in `attrs` are used.
  - The built-in equality checks exist (`port` on line 157 is `match_dst_port`).
  - An attribute without data is skipped (`match_src_zone` was not called).
  The `KeyError` happens only with a `match_foo` method plus a `foo` class attribute that is
  not in `attrs`. The page does not describe that case.
- **Open question:** Should the page warn that a `match_*` method for a name outside `attrs`
  raises `KeyError`?

---

### F16: The matrix actions named on the page differ from those `enforce_matrix` returns

- **Rating:** Withdrawn
- **Doc location:** `docs/user/lib_use_cases_acl.md:122`
- **Code location:** `netutils/acl.py:331-336`
- **What the code does (run):** I used a matrix with `allow: ["6/80"]` and
  `notify: ["6/443"]`, from `10.1.1.0/24` to `10.2.2.0/24`:
  ```
  tcp/www-http -> [{'obj': ('10.1.1.1', '10.2.2.2', '6/80'), 'action': 'allow'}]
  tcp/https -> [{'obj': ('10.1.1.1', '10.2.2.2', '6/443'), 'action': 'notify'}]
  tcp/22 -> [{'obj': ('10.1.1.1', '10.2.2.2', '6/22'), 'action': 'deny'}]
  ```
- **Reason withdrawn:** Line 122 is an analogy ("You can think of the matrix as an Excel sheet
  ... such as deny, review, approve, etc."). It is not a statement of what `enforce_matrix`
  returns. The code returns only `allow`, `notify` and `deny`, but that does not contradict the
  analogy.
- **Open question:** Should the page name the built-in actions (`allow`, `notify`, `deny`)?

---

### F17: `load_data` runs `validate` but throws away its results

- **Rating:** Withdrawn
- **Doc location:** `docs/user/lib_use_cases_acl.md:78`, `:113-114`
- **Code location:** `netutils/acl.py:217`, `:230-246`
- **What the code does (run):**
  ```
  init succeeded; expanded_rules: 1 | validate results kept on object: []
  calling validate() directly: [{'obj': 'x', 'action': 'deny', 'msg': 'validation failed'}]
  raising validate_ -> ValueError: raised in validate_fail
  ```
- **Reason withdrawn:** The page says `validate` runs the `validate_*` methods during loading,
  and it does. A method that raises an error stops the rule from loading. The page does not
  say that returned results are stored, so dropping them does not contradict it.
- **Open question:** Should the page say that a `validate_*` method must raise an error to stop
  loading, or should `load_data` keep the results?
