# Doc drift findings

## Phase 1

- **Scope:** `docs/user/lib_use_cases_os_version.md` (F1-F4), `docs/user/lib_use_cases.md`
  (F5-F7) and `docs/user/lib_use_cases_acl.md` (F8-F17).
- **Method:** I read the pages and the source only. I ran no code, so every finding below is
  **not verified by execution**. Each result comes from tracing the source by hand.
- **Severity scale:** High, Medium or Low, based on how badly the page would mislead a user
  who copies the example.
- **Source traced:** `netutils/os_version.py`. The API reference page
  `docs/dev/code_reference/os_version.md:3` renders this module's docstrings with
  `::: netutils.os_version`. That makes the docstrings user-facing documentation too.

### Baseline: the values in the two examples match the code

I traced both calls in the example by hand. The keys and values they return match the page
(only the print format differs; see F2):

- `version_metadata("Cisco", "IOS", "15.5")`: `"Cisco"` is not a key in
  `version_metadata_parsers` (`netutils/os_version.py:284-289`), so the default parser runs
  (`:319-320`). `"15.5"` fails `semver_regex`, which needs 3 parts (`:243-255`). It then
  matches `basic_regex` (`:258-267`) and gives `major='15'` and `minor='5'`. The code then adds
  `vendor_metadata=False`. This matches doc lines 18-23.
- `version_metadata("juniper", "junos", "12.4R")`: this goes to `_juniper_junos_version_metadata`
  (`:286-287`, `:313`). The result is `main='12'`, `minor='4'`, `type='R'`, `build=None`,
  `major='12'`, `patch=None`. Because `type` is `r` and `build` is None, `isfrs=True`
  (`:212-215`). The code then adds `vendor_metadata=True`. This matches doc lines 24-40, and
  the key order is the same.

---

### F1: Vendor and OS names are matched case-sensitively, and the page does not say so

- **Severity:** Medium
- **Doc location:** `docs/user/lib_use_cases_os_version.md:11` and `:13`. The rendered
  docstring is also affected (`netutils/os_version.py:296-297`, shown through
  `docs/dev/code_reference/os_version.md:3`).
- **Code location:** `netutils/os_version.py:286-287`, `:311-317`
- **What the doc says:** The page lists the parser as "Juniper JunOS" (line 11) and refers to
  "Juniper JunOS parsed versions" (line 13). It never says the arguments must be lowercase.
  The `version_metadata` docstring gives the arguments in mixed case:
  ```
  vendor (str): Vendor name (Ex: "Juniper")
  os_type (str): OS Type (Ex: "JunOS")
  ```
- **What the code does:** The lookup is an exact, case-sensitive dictionary match on
  `"juniper"` and `"junos"`. Any other casing does not raise an error. It quietly falls back
  to the default SemVer parser and sets `vendor_metadata` to False.
- **Evidence:**
  ```python
  286    "juniper": {
  287        "junos": _juniper_junos_version_metadata,
  ...
  311    if vendor in version_metadata_parsers:
  312        try:
  313            parsed_version = version_metadata_parsers[vendor][os_type](version)  # type:ignore
  314            parsed_version.update({"vendor_metadata": True})
  315        except KeyError:
  316            parsed_version = version_metadata_parsers["default"](version)  # type:ignore
  317            parsed_version.update({"vendor_metadata": False})
  318    else:
  319        parsed_version = version_metadata_parsers["default"](version)  # type:ignore
  ```
- **Impact:** The code example itself is correct because it uses lowercase. But a user who
  follows the prose or the docstring examples (`"Juniper"`, `"JunOS"`) gets the default
  parser's output with no warning. They lose the JunOS keys (`isfrs`, `type`, `service`, and
  so on).

---

### F2: The example output is not what the Python REPL prints

- **Severity:** Low
- **Doc location:** `docs/user/lib_use_cases_os_version.md:19-23`, `:25-40`
- **Code location:** `netutils/os_version.py:306`, `:308`. These are the docstring doctests
  for the same two calls.
- **What the doc says:** The output is shown as a multi-line dictionary with double-quoted
  keys and trailing commas:
  ```
  {
      "major": "15",
      "minor": "5",
      "vendor_metadata": False,
  }
  ```
- **What the code does:** The function returns a plain `dict`. The REPL prints its `repr` on
  one line with single quotes. The module's own doctest shows this:
  ```python
  306        {'major': '15', 'minor': '5', 'vendor_metadata': False}
  ...
  308        {'isservice': False, 'ismaintenance': False, 'isfrs': True, 'isspecial': False, 'service': None, 'service_build': None, 'service_respin': None, 'main': '12', 'minor': '4', 'type': 'R', 'build': None, 'major': '12', 'patch': None, 'vendor_metadata': True}
  ```
- **Impact:** The values are correct, so this is cosmetic. But the block uses `>>>` prompts,
  so readers will expect real REPL output. Any doctest-style check of this page would fail.
- **Maintainer question:** Is the pretty-printed format intentional for readability? If so,
  should the block drop the `>>>` prompts or use `pprint`?

---

### F3: The page says output follows "the standards of the vendor", but the default parser always uses SemVer, and its keys depend on the input

- **Severity:** Low
- **Doc location:** `docs/user/lib_use_cases_os_version.md:6`, `:10`, `:18-23`
- **Code location:** `netutils/os_version.py:222-281`
- **What the doc says:** "deconstructs that value into the standards of the vendor" (line 6).
  The page lists a "Default Parser" (line 10) and shows only a 2-part example that returns
  `major`, `minor` and `vendor_metadata`.
- **What the code does:** The default parser does not depend on the vendor. It applies
  SemVer 2.0.0 to any vendor that has no custom parser, such as Cisco IOS in the example. The
  keys it returns depend on the input:
  - A full SemVer string also returns `patch`, `prerelease` and `buildmetadata`.
  - A string that matches neither regex returns an `Error` key instead of version fields.
- **Evidence:**
  ```python
  223    """Parses version value using SemVer 2.0.0 standards. https://semver.org/spec/v2.0.0.html.
  ...
  232        >>> _basic_version_metadata("10.20.30")
  233        {'major': '10', 'minor': '20', 'patch': '30', 'prerelease': None, 'buildmetadata': None}
  ...
  281    return {"Error": "Unable to evaluate the version number entered."}
  ```
- **Impact:** A user who copies the Cisco example and changes the version to 3 parts (for
  example `"15.5.1"`) gets more keys than the page shows. A user who passes an unparseable
  string gets an `Error` key with no exception. Neither result is described on the page.
- **Maintainer question:** Should the page describe the default parser as SemVer-based and
  list the keys it can return, including the `Error` case?

---

### F4: The page title covers all OS version tools, but only `version_metadata` is documented

- **Severity:** Low (unsure whether this counts as drift or just missing coverage)
- **Doc location:** `docs/user/lib_use_cases_os_version.md:1-3`
- **Code location:** `netutils/os_version.py:9` (`get_upgrade_path`), `:78`
  (`compare_version_loose`), `:107` (`compare_version_strict`)
- **What the doc says:** "# OS Version Tools", then "The OS Version Tools are used for working
  with versioning systems." The page then covers only version parsing.
- **What the code does:** The module also has three public functions that this page does
  not mention:
  ```python
  9    def get_upgrade_path(current_version: str, target_version: str, firmware_list: t.List[str]) -> t.List[str]:
  78   def compare_version_loose(current_version: str, comparison: str, target_version: str) -> bool:
  107  def compare_version_strict(current_version: str, comparison: str, target_version: str) -> bool:
  ```
  I searched with `grep -rn "os_version\|version_metadata\|compare_version\|get_upgrade_path" docs mkdocs.yml`.
  Outside the release notes, these functions appear only in the Jinja filter table
  (`docs/user/include_jinja_list.md:68-71`) and in the auto-generated code reference.
  `docs/user/lib_upgrade_paths.md` covers the `UPGRADE_PATHS` constant rules but does not
  mention `get_upgrade_path`.
- **Impact:** A user would not learn from this page that version comparison and upgrade-path
  helpers exist. Nothing on the page is wrong, though.
- **Maintainer question:** Should this page cover all the public `os_version` functions, or
  is it meant to cover only version parsing (in which case the title and intro could say so)?

---

## Page: `docs/user/lib_use_cases.md`

### Baseline: the examples on this page

I read these without running them:

- **`vlanlist_to_config` (doc lines 41-55):** The returned values and the printed
  `switchport` lines match the function's docstring example (`netutils/vlan.py:30-31`,
  `:36-44`). The only difference is the print format of the list (see F6).
- **`canonical_interface_name` (doc lines 75-81):** The calls and results are the same as the
  docstring doctest (`netutils/interface.py:125-129`), which is not marked `+SKIP`.
- **`compare_cisco_type5` (doc lines 62-68):** The calls are the same as the docstring, but the
  docstring marks both with `# doctest: +SKIP` (`netutils/password.py:146-149`). See F7.

---

### F5: The "Function Groupings" list leaves out some modules, and the Library Mapper line names only some of the libraries

- **Severity:** Low
- **Doc location:** `docs/user/lib_use_cases.md:7-32`, especially `:22`
- **Code location:** `netutils/acl.py:151`, `:487`; `netutils/running_config.py:6`;
  `netutils/lib_mapper.py:7-553`
- **What the doc says:** "Included to date are groupings of:" followed by a list. The list has
  no entry for ACL or for Running Config. Line 22 says: "Library Mapper - Provides mappings in
  expected vendor names between Netmiko, NAPALM, pyntc, ntc-templates, pyats, and scrapli."
- **What the code does:**
  - It has an ACL grouping (`class ACLRule`, `class ACLRules`), which has its own user page,
    `lib_use_cases_acl.md`.
  - It has a Running Config function (`def get_running_config_command(platform: str) -> str:`
    at `netutils/running_config.py:6`).
  - `lib_mapper.py` defines mappers for more libraries than the six listed, for example:
    ```
    7:AERLEON_LIB_MAPPER   68:CAPIRCA_LIB_MAPPER   128:DNACENTER_LIB_MAPPER   149:LIBRENMS_LIB_MAPPER
    410:ANSIBLE_LIB_MAPPER   474:HIERCONFIG_LIB_MAPPER   487:NETUTILSPARSER_LIB_MAPPER
    520:FORWARDNETWORKS_LIB_MAPPER   540:NCCLIENT_LIB_MAPPER   553:NIST_LIB_MAPPER
    ```
- **Impact:** Nothing on the page is wrong, but it is incomplete. A reader using this page as
  the index of what the library can do would miss the ACL and running-config features and most
  of the supported mapper libraries.

---

### F6: The `vlanlist_to_config` output is not what the Python REPL prints

- **Severity:** Low
- **Doc location:** `docs/user/lib_use_cases.md:45-46`
- **Code location:** `netutils/vlan.py:30-31` (docstring doctest)
- **What the doc says:** `["1-3,5,6,1000,1002,1004,1006,1008,1010,1012,1014", "1016,1018"]`
  (double quotes)
- **What the code does:** It returns a `list[str]`. The REPL prints it with single quotes, as
  the module doctest shows:
  ```python
  30        >>> vlanlist_to_config([1, 2, 3, 5, 6, 1000, 1002, 1004, 1006, 1008, 1010, 1012, 1014, 1016, 1018])
  31        ['1-3,5,6,1000,1002,1004,1006,1008,1010,1012,1014', '1016,1018']
  ```
- **Impact:** The values are correct, so this is cosmetic. It is the same kind of issue as F2:
  the block uses `>>>` prompts, but the output is not what a real REPL prints.

---

### F7: The `compare_cisco_type5` example needs `crypt` or the optional `legacycrypt` package, and the page does not say so

- **Severity:** Medium (unsure; this depends on the reader's Python version and installed
  extras)
- **Doc location:** `docs/user/lib_use_cases.md:59-69`
- **Code location:** `netutils/password.py:20-31`, `:150-152`, `:258-263`; `pyproject.toml:33`,
  `:39`, `:47`
- **What the doc says:** The page shows `compare_cisco_type5(...)` returning `True` and `False`.
  It does not mention any requirement.
- **What the code does:**
  - `compare_cisco_type5` calls `encrypt_cisco_type5`.
  - `encrypt_cisco_type5` raises `ImportError` when neither the standard-library `crypt`
    module nor the optional `legacycrypt` package can be imported.
  - `legacycrypt` is an optional extra only.
  - The docstring examples for both functions are marked `# doctest: +SKIP`, so the test suite
    does not run these doc values.
- **Evidence:**
  ```python
  20 try:
  21     import crypt  # pylint: disable=deprecated-module
  ...
  26         import legacycrypt as crypt
  ...
  30     except ModuleNotFoundError:
  31         HAS_CRYPT = False
  ...
  258    if not HAS_CRYPT:
  259        raise ImportError(
  260            "Your version of Python does not have crypt support built in. "
  261            "Please install legacycrypt, such as `pip install legacycrypt` when "
  ...
  147        >>> compare_cisco_type5("cisco","$1$nTc1$Z28sUTcWfXlvVe2x.3XAa.")  # doctest: +SKIP
  ```
  ```toml
  33 python = ">=3.10,<3.15"
  39 legacycrypt = {version = "0.3", optional = true}
  47 optionals = ["jinja2", "jsonschema", "legacycrypt", "napalm", "rpds-py"]
  ```
- **Impact:** If the reader's Python has no `crypt` module and they did not install the extra,
  the copied example raises `ImportError` instead of returning `True`/`False`.
- **Not verified:** I did not run this in this phase. The repository does not say which Python
  versions have no `crypt` module, so I have not stated which versions are affected.
- **Maintainer question:** Should the page add a note that type 5 functions need
  `netutils[optionals]` or `legacycrypt` on some Python versions?

---

## Page: `docs/user/lib_use_cases_acl.md`

### Baseline: the three examples on this page match the code

I traced these by hand and did not run them:

- **`_cartesian_product` example (doc lines 30-50):** This is the same as the docstring doctest
  at `netutils/acl.py:107-126`. The logic at `:128-137` produces 2×2×2 = 8 products in the
  order shown.
- **Simple Example (doc lines 185-227):**
  - `tcp/www-http` becomes `6/80`. `"www-http"` is the last name mapped to port 80
    (`netutils/data_files/protocol_mappings.py:62-64`), so it is the name kept in
    `TCP_NAME_TO_NUM` (`netutils/protocol_mapper.py:35`).
  - All three new sources fall inside existing rule 2's `192.168.1.0/24`, and the destination
    `172.16.0.10` is inside `172.16.0.0/16`. The rule matches, so the result is `'permit'`.
  - `10.1.1.1` is not in `192.168.0.0/24`, `10.0.0.0/16` or `192.168.1.0/24`, so
    `ACLRules.match` returns `item.deny`, which is `'deny'` (`netutils/acl.py:521`).
- **Inherit Example (doc lines 232-302):**
  - Sources: `red` becomes 10.1.1.1, 10.2.2.2 and 10.3.3.3; `blue` becomes 10.3.3.3; plus
    10.4.4.4.
  - Destination: `white` becomes 10.1.1.1 and 10.2.2.2.
  - That gives 4×2 = 8 products. `filter_same_ip` (`:219-220`) removes the two where source
    equals destination, which leaves the 6 rows shown, in the order shown.

---

### F8: The page says `validate` looks for `process_*` methods, but the code looks for `validate_*`

- **Severity:** Medium
- **Doc location:** `docs/user/lib_use_cases_acl.md:64`
- **Code location:** `netutils/acl.py:230-239`
- **What the doc says:** "As an example, the `validate` method will dynamically find any
  method that follows `f"process_*` pattern."
- **What the code does:** `validate` runs only the methods whose names start with
  `validate_`:
  ```python
  237        for name in method_order:
  238            if name.startswith("validate_"):
  239                result = getattr(self, name)()
  ```
- **Impact:** The page contradicts itself: line 6 and the next sentence on line 64 both say
  `validate_`. A user who believes line 64 and names a check `process_...` will find that it
  never runs as a validation.

---

### F9: The page names a `process` method that does not exist

- **Severity:** Medium
- **Doc location:** `docs/user/lib_use_cases_acl.md:60` (and the pattern on `:7`)
- **Code location:** `netutils/acl.py:203-215`
- **What the doc says:** "The methods `process` and `match` both follow this pattern. As an
  example, the `process` method will dynamically find any method that follows
  `f"process_{attr}` pattern."
- **What the code does:** `ACLRule` has no method called `process`. The `process_{attr}` lookup
  happens inside `load_data`:
  ```python
  203    def load_data(self) -> None:
  ...
  206        for attr in self.attrs:
  ...
  209            if hasattr(self, f"process_{attr}"):
  210                proccessor = getattr(self, f"process_{attr}")
  ```
  The full list of `def` lines in `class ACLRule` (`:151-484`) is: `__init__`, `load_data`,
  `input_data_check`, `result_data_check`, `validate`, `process_dst_port`, `enforce`,
  `enforce_matrix`, `match_action`, `match_src_ip`, `match_src_zone`, `match_dst_ip`,
  `match_dst_zone`, `match_dst_port`, `match_details`, `match` and `__repr__`. None is named
  `process`.
- **Impact:** A user who calls `rule.process()` gets `AttributeError` (traced, not run). Line
  103-107 of the page describes the real behaviour (`load_data`) correctly.

---

### F10: The description of the `match_details` result keys is wrong

- **Severity:** Medium
- **Doc location:** `docs/user/lib_use_cases_acl.md:159-164`
- **Code location:** `netutils/acl.py:454-464` (and docstring `:418`)
- **What the doc says:**
  - `existing_rule_product`: "The original expanded_rule that existed in this item."
  - `existing_rule`: "The full original rule (not expanded_rule) that existed."
  - `match_rule`: "The full original rule that tested against, only shown in `rules_matched`
    root key."
- **What the code does:**
  ```python
  454            detailed_info = {
  455                "existing_rule_product": existing_rule,  # pylint: disable=undefined-loop-variable
  456                "match_rule": match_rule.processed,
  457                "existing_rule": self.processed,
  458            }
  459            if rules_found[-1]:
  460                detailed_info["match_rule_product"] = rule
  461                rules_matched.append(detailed_info)
  462            else:
  463                rules_unmatched.append(detailed_info)
  ```
  - `match_rule` is in **both** `rules_matched` and `rules_unmatched`, not only in
    `rules_matched`.
  - The key that appears only in `rules_matched` is `match_rule_product`, and the page does not
    mention it.
  - `existing_rule` and `match_rule` hold the **processed** data (`.processed`), not the
    original input. For example, `dst_port` has already been converted to `6/80`.
  - In `rules_unmatched`, `existing_rule_product` is just the last existing product the loop
    compared (see the pylint `undefined-loop-variable` comment). It is not a product that
    matched anything.
  - The docstring at `:418` says "root keys of `rules_matched` and `rules_matched`". One of
    these should be `rules_unmatched`.
- **Impact:** A user who writes code to read the `match_details` output based on this page will
  look for the wrong keys and misread `existing_rule_product` for unmatched products.

---

### F11: The page says `ACLRules` tests against an `ACLRule` object, but `match` needs a plain dict

- **Severity:** Medium
- **Doc location:** `docs/user/lib_use_cases_acl.md:174`
- **Code location:** `netutils/acl.py:509-521`, `:523-534`, `:207`
- **What the doc says:** "Allows you to match the multiple `ACLRule` objects, and test against
  a single `ACLRule` object."
- **What the code does:** `ACLRules.match` and `ACLRules.match_details` wrap their argument in
  `self.class_obj(rule)`, so they expect the raw rule **data**, which is a dict. Their type
  hints and docstrings also say `ACLRule`:
  ```python
  509    def match(self, rule: ACLRule) -> str:
  ...
  513            rule: The `ACLRule` rule to test against the list of `ACLRule`s loaded in initiation.
  ...
  519            if item.match(self.class_obj(rule)):
  ```
  If an `ACLRule` instance is passed, `ACLRule.__init__` stores it as `self.data`, and
  `load_data` then calls `self.data.get(attr)` (`:207`). `ACLRule` has no `get` method, so this
  would raise `AttributeError`. This is traced, not run.
- **Impact:** The page's own example passes a dict and works. A user who follows the prose (or
  the type hint) and passes an `ACLRule` object would get an error.
- **Maintainer question:** Is `ACLRules.match` meant to take a dict? If so, the prose,
  docstring and type hint should all say so.

---

### F12: Setting `dst_port_process = False` does not leave the port unchanged; tracing suggests it breaks loading

- **Severity:** Medium (unsure; traced, not run)
- **Doc location:** `docs/user/lib_use_cases_acl.md:109`
- **Code location:** `netutils/acl.py:209-215`, `:248-260`, `:128-136`
- **What the doc says:** "The `process_dst_port` method processes the `dst_port` attribute by
  converting the protocol and port information, it is enabled by default but controlled with
  the `dst_port_process` attribute."
- **What the code does:** When `dst_port_process` is False, `process_dst_port` returns `None`.
  `load_data` stores that `None` as the processed `dst_port`; it does not keep the original
  value:
  ```python
  259        if not self.dst_port_process:
  260            return None
  ...
  211                _attr_data = proccessor(self.data[attr])
  ...
  214            self.processed[attr] = _attr_data
  ```
  `_cartesian_product` only wraps `str` and `int` values in a list, so `None` is passed to
  `itertools.product` unchanged:
  ```python
  132        if isinstance(value, (str, int)):
  133            values.append([value])
  134        else:
  135            values.append(value)
  136    product = list(itertools.product(*values))
  ```
  By reading, this would raise `TypeError` (`None` is not iterable) whenever a rule has a
  `dst_port` and `dst_port_process = False`.
- **Not verified:** The trace above has not been run.
- **Maintainer question:** What should happen when `dst_port_process` is turned off: keep the
  original `dst_port`, or drop it?

---

### F13: The page's port conversion example (`tcp/https -> 80/443`) does not match the output format, and the `load_data` summary lists the steps in a different order

- **Severity:** Low
- **Doc location:** `docs/user/lib_use_cases_acl.md:85`
- **Code location:** `netutils/acl.py:216-218`, `:264-281`
- **What the doc says:** "allows you to process data (e.g. convert tcp/https -> 80/443),
  expand data, determine Cartesian product ... and verifies schema of result data."
- **What the code does:**
  - `process_dst_port` outputs `"{protocol}/{port}"` with the protocol as a number, so
    `tcp/https` becomes `6/443`, not `80/443` (`https` → 443 at
    `netutils/data_files/protocol_mappings.py:363`; `TCP` → 6 at
    `netutils/data_files/protocol_number_mappings.py:12`):
    ```python
    271                protocol = PROTO_NAME_TO_NUM[protocol.upper()]
    ...
    281            output.append(f"{protocol}/{port}")
    ```
  - The order is also different. The result schema is checked **before** `validate` and before
    the Cartesian product, not after:
    ```python
    216        self.result_data_check()
    217        self.validate()
    218        self.expanded_rules = _cartesian_product(self.processed)
    ```
    (Lines 103-118 of the same page give the correct order.)
- **Impact:** This is a minor error in the prose. The "80/443" text may lead a reader to expect
  output in that form.

---

### F14: The page presents JSON schema checks as available, but does not say they are off by default or depend on an optional package

- **Severity:** Low
- **Doc location:** `docs/user/lib_use_cases_acl.md:77`, `:105-106`
- **Code location:** `netutils/acl.py:10-15`, `:140-148`, `:158`; `pyproject.toml:38`
- **What the doc says:** "It provides options for verifying input data and result data (data
  expanded) with corresponding JSON schemas." Also: "The `input_data_check` method is called
  and verifies the input data based on the specified JSON schema. This is controlled by the
  `input_data_verify` attribute..." For result data, the page says the check is disabled by
  default (`:112`). It gives no default for input data.
- **What the code does:**
  - `input_data_verify` is also `False` by default.
  - When verification is turned on but `jsonschema` (an optional extra) is not installed, the
    code does not raise an error and does not check the schema. It only checks that the data
    is a `dict`:
    ```python
    158    input_data_verify: bool = False
    ...
    144    if HAS_JSON_SCHEMA:
    145        jsonschema.validate(data, schema)
    146    else:
    147        if not isinstance(data, dict):
    148            raise ValueError()
    ```
- **Impact:** A user who turns on `input_data_verify` without `jsonschema` installed would
  believe their data was schema-checked when it was not.

---

### F15: The page says `match_{attr}` is called for each item in `self.attrs`, but the code looks up `match_*` methods with `dir()`

- **Severity:** Low
- **Doc location:** `docs/user/lib_use_cases_acl.md:154`, `:156-157`
- **Code location:** `netutils/acl.py:420-427`, `:154`, `:399`
- **What the doc says:**
  - "For each `self.attrs`, a method name matching `f"match_{attr}"`... is called."
  - "Equality checks are done on `src_zone`, `dst_zone`, `action`, and `port` by default."
  - "description as example would not be a good candidate to match on."
- **What the code does:**
  - The list of attributes to match is built from every `match_*` method on the object, not
    from `self.attrs`. An attribute is skipped if the rule being tested does not have it:
    ```python
    421        for name in dir(self):
    422            if name.startswith("match_"):
    423                obj_name = name[len("match_") :]  # noqa: E203
    424                # When an attribute is not defined, can skip it
    425                if not hasattr(match_rule, obj_name):
    426                    continue
    ```
  - The port method is `match_dst_port` (`:399`); there is no `port` attribute.
  - `description` is not in `attrs` (`:154`:
    `["name", "src_ip", "src_zone", "dst_ip", "dst_port", "dst_zone", "action"]`).
- **Impact:** This matters to users who subclass `ACLRule`. A custom `match_foo` method is
  picked up even when `foo` is not in `self.attrs`. Because `expanded_rules` is built only from
  `self.attrs`, tracing suggests such a method would cause a `KeyError` at `:441-442`. This is
  not verified.

---

### F16: The matrix actions named on the page differ from the ones `enforce_matrix` returns

- **Severity:** Low (unsure whether the page's wording is meant only as an illustration)
- **Doc location:** `docs/user/lib_use_cases_acl.md:122`
- **Code location:** `netutils/acl.py:331-336`
- **What the doc says:** "...perform whatever action it states, such as deny, review, approve,
  etc."
- **What the code does:** `enforce_matrix` returns only the actions `allow`, `notify` and
  `deny`:
  ```python
  331            if port in self.matrix.get(src_zone, {}).get(dst_zone, {}).get("allow", []):
  332                actions.append({"obj": as_tuple, "action": "allow"})
  333            elif port in self.matrix.get(src_zone, {}).get(dst_zone, {}).get("notify", []):
  334                actions.append({"obj": as_tuple, "action": "notify"})
  335            else:
  336                actions.append({"obj": as_tuple, "action": "deny"})
  ```
- **Maintainer question:** Should the page name the actions the built-in matrix actually uses
  (`allow`, `notify`, `deny`)?

---

### F17: `load_data` runs `validate` but throws away its results

- **Severity:** Low (unsure whether this is intended)
- **Doc location:** `docs/user/lib_use_cases_acl.md:78`, `:113-114`
- **Code location:** `netutils/acl.py:217`, `:230-246`
- **What the doc says:** "Provides the ability to validate data..." and "The `validate` method
  validating the rule using a series of custom methods starting with `validate_` prefixes."
- **What the code does:** `validate()` collects the dicts and lists that `validate_*` methods
  return, then returns them. But `load_data` calls it without keeping the return value:
  ```python
  217        self.validate()
  ```
  During initialisation, a `validate_*` method that returns a failure dict has no visible
  effect. Only an exception raised inside the method stops the rule from loading.
- **Maintainer question:** Should `validate_*` methods raise exceptions to signal failure? If
  so, the page should say so. Otherwise, should `load_data` keep the results somewhere
  (for example on `self`)?
