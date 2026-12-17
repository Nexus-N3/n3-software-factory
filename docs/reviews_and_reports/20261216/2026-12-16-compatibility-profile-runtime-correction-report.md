# Compatibility profile runtime correction

16 December 2026

## Confirmed cause and reproduction

The recently introduced literal-matching deny patterns are emitted by installed Codex **0.177.4** as native XML **glob selectors**, rather than path selectors. An actual captured entry is structurally:

```xml
<entry access="deny" escalatable="false">
  <glob>/disposable/repository/[.]env</glob>
</entry>
```

The previous `_profile()` parser looked only for `path`, then `special`. Neither exists on a glob entry, so the selected child was `None`; accessing `child.text` reproduced the owner's exact `AttributeError`. These denies also appear in read-only profiles, so verification encountered the defect in the planning profile before reaching write-profile checks.

Reproduction used the current `native_configuration()` filesystem permissions, an empty temporary native home, and disposable source/scratch paths. No model turn, account request, authentication, registered target command or genuine specialist invocation was used.

The normal no-inference prompt diagnostic failed before producing a prompt because this restricted runner masks the native daemon directory: `error building bubblewrap command: app-server socket directory must be a user-owned directory with mode 0700`. A second **diagnostic-only** invocation added `project_doc_max_bytes=0` to avoid that blocked instruction read. It exited 0 and produced the profile above with the filesystem permissions unchanged. Passing that captured prompt to the original parser reproduced `AttributeError: 'NoneType' object has no attribute 'text'`.

That diagnostic override was not added to application code. It does not establish repository instruction loading or full native acceptance. The production instruction-marker check remains required and unchanged.

## Correction

Only the compatibility parser/check handling, its focused tests and fixture, and this report were changed.

`_profile()` now recognises native `path`, `special` and `glob` selectors and compares the complete projection with the configured authority. Comparisons retain both selector type and exact text: a glob cannot be substituted with a path, expanded into selected files, broadened into another pattern or omitted. Access values must match; glob access must remain deny. The repository instruction-marker comparison is retained.

Validation rejects unknown selectors/attributes/sections, missing or multiple selectors, empty/nested selectors, duplicate rules, unsupported access/escalation authority, malformed XML and missing/multiple profiles. It does not merge multiple profiles or silently skip unrecognised permission entries.

`run_checks()` catches the parser's explicit validation error and records a **failed `<stage>-authority-and-instructions` check with a meaningful reason**. A mismatched projection also records a failure. Boundary tool probes are not run for that unverified profile. Other diagnostics may continue to collect evidence; the failed assessment cannot be accepted.

The CLI uses that failed assessment and exits 1. The Settings verification route records it and redirects normally to Settings, where the failure and check details are available and no acceptance form is offered. A successful assessment still awaits a separate explicit owner decision. No broad catch-and-ignore workaround was added.

The native permission builder, transport, write-profile checks, protected owner work handling, UI design, workflow scope and execution controls were not changed.

## Actual verification

A maintained fixture, `tests/fixtures/native-permission-profile-globs.xml`, preserves the actual failing native structure with diagnostic roots normalised. Tests compare it against the current configuration builder and exercise exact authority and instruction matching, missing rules, selector-type/pattern/access changes and malformed/unknown structures.

| Verification | Actual result |
| --- | --- |
| Captured native prompt replay with corrected parser and unchanged expected filesystem | Exact filesystem match; instruction marker expected absent for the diagnostic-only capture |
| Complete compatibility test module, including actual-structure and CLI/UI assessor regressions | **68 passed in 1.92 s** |
| Existing activation and CLI regressions | **37 passed, 1 deselected in 20.92 s** |

Commands from the prepared source environment:

```bash
.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_compatibility.py \
  --basetemp=/tmp/compat-profile-verified --tb=short

NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -B -m pytest -q \
  -p no:cacheprovider tests/test_activation.py tests/test_cli.py \
  -k 'not test_activation_http_approval_boundary_fake_only' \
  --basetemp=/tmp/compat-profile-dispatch --tb=short
```

The integration regressions run the real assessor/parser, CLI command and UI verification/Settings endpoints with trusted offline native diagnostic responses. They cover successful glob verification awaiting approval and unknown-selector failures, persist the named failed checks, prevent boundary probes for invalid profiles, and verify that no assessment is automatically accepted. The UI routes are exercised through the existing direct endpoint test helper; this is not browser/HTTP transport verification. The existing HTTP test remains deselected because of the previously established restricted-runner limitation.

Initial focused tests exposed fixture expectation/serialization issues and a guide-profile stub error; these were corrected before the final passing run. No remaining focused regression failure is being omitted. A broad unrelated suite was not repeated for this parser-only correction.

## Preservation, compatibility and remaining limitations

Before/after inventories confirm **all 34 registered target repository files** and **all 86 private workspace files** remain byte-for-byte unchanged. No existing activity record, planning document, invocation evidence or compatibility index was edited. Temporary diagnostic homes were removed; captured reproduction and test evidence remain under `/tmp/compat-profile-defect/`, `/tmp/compat-profile-reproduce.log`, `/tmp/compat-profile-verified.log`, `/tmp/compat-profile-dispatch.log` and the `/tmp/compat-profile-preservation-*.json` inventories.

The assessor source participates in the compatibility fingerprint. This correction intentionally changes it to:

```text
ce4c2e158c23ac862db82523ac5515e33d5e9a40282a43767b2dfa545439c84b
```

Historical acceptance was not migrated or renewed. Full native verification, repository instruction loading and target-specific write-profile acceptance still require successful verification in the normal owner environment. The diagnostic-only prompt capture and offline fixtures do not satisfy those acceptance requirements.

The running Software Factory UI was not stopped, restarted, terminated or replaced. **The owner must restart/reload the application process again to load this correction**, then select **Verify installed Codex compatibility** in Settings. Inspect every failed/incomplete check; explicitly approve only a successful current assessment. No genuine invocation or compatibility acceptance was performed on the owner's behalf. No dependencies were installed and no commit, push, merge or deployment occurred.

Work stops with this focused runtime defect corrected and the stated verification complete.
