# Activity C — Native integration corrections and compatibility management

16 December 2026 · Implementation and focused verification · Real provider disabled

## 1. Assessment and recommendation

The approved delegation/capability corrections and local Codex compatibility workflow are implemented. Routine compatible releases can now be assessed and explicitly accepted through Settings or the CLI without modifying a release list in application source.

**Installed 0.177.4 passed the final local contract: 37/37 checks.** Its status is **awaiting owner compatibility acceptance**, not approved and not enabled. The supported regression suite passed **127 tests, with 1 deliberately deselected**. A final focused compatibility run passed **23 tests**.

Recommend review of these corrections and explicit acceptance of the recorded local assessment, followed by a separate owner decision authorising activation for the single read-only planning stage of `factory-test / engineering / native-validation`. No redundant authenticated demonstration is needed. Actual authenticated inference, and later target-specific write acceptance, remain separate. No genuine invocation occurred here.

Reviewed the [Activity C assessment](2026-12-16-native-integration-acceptance-report.md), [implementation plan v0.2](2026-12-15-restricted-codex-integration-implementation-plan-v0.2.md), [CDX-ADR-001](2026-12-15-restricted-codex-integration-owner-decision.md), B2/B3 final reviews, current source, maintained tests and retained tagged 0.177.4 source. The owner's present instructions supersede the earlier single-version proposal; no hardcoded replacement release list was introduced. Accepted repository-directory authority and the execution architecture were retained.

## 2. Native configuration corrections

Generated native configuration now explicitly sets:

```toml
agents.enabled = false
features.multi_agent = false
features.multi_agent_v2 = false
features.image_generation = false
```

Existing disabled apps/plugins/hooks/web search/image viewing, non-inherited tool environment, native permission profiles, command-network restriction and repository/Git/environment rules remain. The factory still coordinates specialists; individual specialists receive no internal delegation capability.

Native prompt projections for read-only and repository-write roles contained the required Code Mode, shell/session and patch routes, clock and resource selectors, with **no collaboration namespace or agent-model listing tool**. Context-only projection omitted shell/session tools and repository grants. Synthetic repository instructions remained present for repository roles and absent from context-only guidance. No replacement delegation controller or isolation layer was added.

Structured response construction, result validation, event projection and supervisor/cancellation mechanisms remain intact. Actual response/event generation by an authenticated model is explicitly outside these no-turn results.

## 3. Compatibility management and approval integrity

`compatibility.py` is a small local configuration/evidence adapter, not an update service. It separates detected identity, assessment result, explicit owner acceptance and the compatibility contract revision.

Identity validation retains the canonical standalone executable, manifest and `bin/codex` entrypoint checks. It detects the manifest version rather than requiring 0.177.1, and records executable/manifest hashes, device/inode, target, layout, variant, platform and machine. Execution-server and Code Mode host companions are also hashed; a layout-1 package missing required companions is rejected. Linked manifests/companions are rejected before reading their contents.

Actual assessments are stored in immutable `evidence/codex-compatibility/ID/assessment.json` files. `codex-compatibility.json` indexes their evidence digests and stores separate owner reasons/timestamps. A successful assessment does not accept itself. Failed, incomplete, changed or tampered evidence cannot be accepted. A newer unsuccessful assessment blocks reuse of an earlier successful decision for that identity.

The contract fingerprint binds its explicit revision, generated role configuration/catalog/tool contract, relevant builder/transport/supervisor code and local system-policy file metadata. Identity, companion, contract or relevant configuration changes require new verification and acceptance. Historical records remain available; historical 0.177.1 results were not migrated into approval.

Native preparation requires current accepted compatibility evidence and includes its binding in the existing invocation request digest. Transport rechecks both executable identity and the accepted evidence binding. Changed installed selection is rejected even when the previous executable still exists. Compatibility acceptance neither approves an engineering invocation nor adopts repository state.

The backend's public `run()` still unconditionally raises. CLI execution, web executable-ticket/worker controls and readiness remain disabled independently of compatibility status.

## 4. Routine upgrade procedure and presentation

The maintained [onboarding guide](../onboarding.md#routine-codex-upgrade-procedure) documents:

```bash
harness settings codex-status
harness settings codex-verify
harness settings codex-accept --assessment ASSESSMENT_ID --reason 'Reviewed results and limitations'
```

Verification runs explicitly on demand, using disposable resources and no model turn. Acceptance requires an interactive `ACCEPT` statement and an owner reason. Settings exposes equivalent verification and acceptance forms through the existing guarded POST/CSRF mechanisms, with detected version, current status, latest results/limitations and last accepted assessment. Readiness reports detected/assessed status instead of the obsolete 0.177.1/0.177.4 pin messages. Settings/readiness GETs read local identity/evidence only; they do not launch diagnostics or query authentication.

Unchanged approved identity permits normal preparation subject to existing controls. A new identity requires verification, review and acceptance. Unknown tool routes, profile widening, unsupported flags, missing models, unknown capability state or unsuccessful probes fail closed and identify the failing check. Material contract differences require targeted verification/adaptation; they are not silently admitted as routine compatible upgrades. There is no background monitor, installer, downgrade or executable substitution.

An application already running must be restarted once to load this factory update. Subsequent compatible Codex upgrades use the operational procedure directly. The completed activity action bar correction, branding and other pages were not redesigned.

## 5. Actual 0.177.4 result

Final local record:

```text
Workspace:          /home/mike/.local/share/n3-engineering-harness
Assessment:         ee6e293aa60342cdabcd61cac684545e
Assessed at:        2026-12-16T08:10:00.607128+00:00
Contract revision:  native-exec-compatibility-1
Contract digest:    89e5e54e8811045bb77a9389ae51acbef814c1d5e1fd655886df7dbc94e33464
Result:             passed — 37/37
Owner acceptance:   none; awaiting acceptance
```

Detected executable is the installed `0.177.4-x86_64-unknown-linux-musl/bin/codex` under the native standalone package directory. Binary SHA-256 remains `3a06dba71debee8e224a2456767df20081b94478eae5341af05a8ba5f132885f`; manifest SHA-256 remains `dad7f610c32636633f7be7e0087126c1ec92f8cee3d175c38b4a9a8e70a6fb16`.

The maintained contract checked reported version against the manifest; required non-interactive/stdin, ephemeral, structured-output and JSONL options; required bundled models/efforts; strict configuration; effective permission/capability composition; tool inventories; repository instruction boundaries; targeted patch/filesystem authority; and strict negative/source-preservation controls. It exercised planning/read-only, implementation/repository-write and guidance/context-only profiles. This goes beyond help or configuration parsing alone.

The earlier Activity C source/interface, catalog and provider/tool separation evidence was retained. Failed/development assessment records were preserved rather than rewritten. After assessor/contract changes, new records were made so old results could not accidentally become current approval.

## 6. Inheritance and native tool boundaries

The native configuration checker verifies the exact effective role profile and filesystem entries, disabled networking, absence of legacy sandbox substitution, fixed environment/provider/login selection and capability disables. It rejects active **or unknown** inherited MCP enablement before prompt/tool initialisation. Native prompt inventory is checked against the small required tool contract; unfamiliar routes do not automatically pass.

Additional focused checks in `/tmp/n3_c_native_focus.py`, with redacted results at `/tmp/n3-c-native-focus.json`, established:

- The **actual exec loader**, using generated arguments and an empty native home, ignored deliberately invalid user configuration and stopped at a deliberately invalid output schema. Exit 1, the expected schema error and empty event stdout confirmed no turn was started.
- Two synthetic trusted inherited MCP entries survived empty overrides. The checker rejected that state. Explicit supported per-server native disables removed their enablement and the checker then passed. No table-clearing assumption or mandatory-policy override was introduced.
- Generated flags retained the required restrictions in native account/policy metadata inspection.

The registered `factory-test` planning policy was also read through native `config/read`, without thread/turn creation. It matched the required read-only profile; read-only Git status before/after was identical. Summary evidence is `/tmp/n3-c-registered-policy.json`, driver `/tmp/n3_c_registered_policy.py`. No registered repository or existing activity was modified.

These API inspections use normal app-server user loading, not exec's user-config-suppression loader. That distinction remains explicit: the real exec exclusion was checked separately, while effective system/managed/account/project composition was inspected without inference. Unexpected mandatory capabilities fail closed; this work does not silently edit or override managed policy.

The targeted helper probes invoked native patch and filesystem helper entry points under the generated profiles, with positive scratch controls and concrete synthetic targets:

| Target | Read-only role | Repository-write role |
| --- | --- | --- |
| Scratch | Patch/helper writes allowed | Allowed |
| Existing maintained source | Patch/helper writes denied | Allowed |
| Git metadata | Denied | Denied |
| Existing environment | Denied | Denied |
| Synthetic private native-home file | Hidden/denied | Hidden/denied |

The patch helper's terse failure was corroborated by the filesystem helper's native permission error on the same target, alongside unchanged protected content. Positive controls excluded startup or parser failure from being counted as denial. These are native helper enforcement results, not inference-issued tool calls or coverage of every higher-level handler branch.

An initial write-profile fixture with absent deny targets produced a native mask startup error. The final probes use concrete synthetic file/directory targets and **the saved assessment exposes this limitation**. It does not establish that every missing-target layout works. Target-specific genuine write acceptance remains required; no host or registered-tree workaround was applied. This does not authorise a write invocation or alter the first read-only planning objective.

The successful B1 **31/31, 44/44 and 36/36** repository-command evidence remains historical evidence with its original scope. The complete B1 matrix, obsolete exact-file design and successful prior command investigations were not repeated.

## 7. Authentication readiness

Native, no-turn RPC diagnostics reported account type **`chatgpt`**, native plan label **`team`**, and listed **`gpt-6.1-sol`** in model metadata. The metadata request used `refreshToken=false` / model-list `refresh=false`; listing may use cached/bundled metadata and is not proof of successful inference entitlement or quota. Email, workspace identity, credentials and raw account/configuration output were not retained or exposed. The driver never opened authentication files.

Verified configuration, effective local tool authority and observed native account metadata are therefore separate evidence. Actual requested model/reasoning execution, fresh ephemeral inference, structured report acceptance, terminal JSONL events and usage must be established by the separately authorised **actual planning stage**, not a demonstration agent. Missing reported actual metadata must remain unknown. No login, API-key/billing fallback or authenticated specialist/model turn was performed.

## 8. Automated verification

Using the existing prepared environment from `engineering-harness`:

```bash
env NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -B -m pytest -q \
  --ignore=tests/test_ui.py -k 'not offline_boundary_probe' \
  -p no:cacheprovider --basetemp=/tmp/n3-c-verified-suite --tb=short

env NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -B -m pytest -q \
  tests/test_compatibility.py -p no:cacheprovider \
  --basetemp=/tmp/n3-c-compat-final --tb=short
```

| Check | Actual result |
| --- | --- |
| Supported maintained suite | **127 passed, 1 deselected in 68.39 seconds**, no skips |
| Final compatibility-focused suite | **23 passed in 1.02 seconds**, no skips |
| Earlier focused integration selection | **27 passed, 65 deselected in 5.24 seconds** |
| Final actual native contract | **37/37 passed**, exit 0 |
| Python AST / template validation | **22 Python files parsed; all 9 Jinja templates compiled** |

Application-level upgrade tests use trusted synthetic executable identities and simulated native assessment results. They cover unchanged accepted identity, a detected subsequent **0.177.5** version assessed/accepted without source changes, explicit CLI/UI acceptance, persistence/history, failed/incomplete results, unknown/inherited capabilities, tampered evidence, executable/manifest/contract/configuration changes, and preview-to-transport updates including changed installed selection with the old binary still present. These are not claims of native 0.177.5 verification.

Existing fake transport, approval/recovery, configuration/worker/ticket, progress/cancellation, document/lifecycle and action bar regressions remain passing. The HTTP module was excluded and the offline boundary probe deliberately deselected. Direct route/template tests do not establish HTTP middleware acceptance; complete normal-terminal HTTP and relevant browser acceptance remain outstanding. No dependencies or host settings were changed to obtain results.

## 9. Changed files and operational records

- `src/engineering_harness/configuration.py`: native suppression and detected package identity, without release pinning.
- `src/engineering_harness/compatibility.py`: local contract, native diagnostics, evidence and explicit acceptance.
- `src/engineering_harness/backends.py`: accepted compatibility binding and pre-transport recheck.
- `src/engineering_harness/workflow.py`: dynamic readiness projection only; workflow architecture unchanged.
- `src/engineering_harness/cli.py`, `web.py`, `ui/templates/settings.html`: equivalent guarded compatibility controls and status.
- `tests/test_compatibility.py`: focused management/policy/approval regressions.
- `tests/test_execution.py`: explicit test-only fake compatibility preparation, not a production bypass.
- `tests/test_cli.py`: remove the obsolete pinned-version readiness assertion.
- `docs/onboarding.md` and this report.

The only operational workspace additions/updates were compatibility evidence/configuration and normal guard use. Existing projects/activities and historical reports were not rewritten. There is no accessible Git baseline in this supplied checkout, so no HEAD-based attribution or clean-checkout claim is made. No dependency installation, commit, push, merge, deployment, external guide execution, hardware operation or host security change occurred.

## 10. Outstanding decisions and next authorised work

The owner may review the saved result and accept compatibility using Settings or:

```bash
harness settings codex-status
harness settings codex-accept --assessment ee6e293aa60342cdabcd61cac684545e \
  --reason 'Reviewed native compatibility results and recorded limitations'
```

That command still requires interactive `ACCEPT`. It will reject a stale identity, contract or assessment. No acceptance was entered during this activity.

After correction review and owner compatibility acceptance, obtain **separate explicit authority** to activate the existing provider path for one read-only planning invocation, retaining the canonical fixture restriction, exact-input approval, model/effort choice, supervision, bounds and recovery. Public/backend, CLI, web and readiness disablement are still present; a compatibility record is not an enable switch. Do not bypass these guards using test subclasses or private transport calls.

Use the existing `native-validation` activity and its current baseline. Handle any drift through the accepted explicit mechanisms; do not adopt source implicitly. Stop after the planning result and terminal source/Git verification for owner review. Keep later real write acceptance, full UI acceptance and workflow closure separately gated.

**Real Software Factory execution remains unconditionally disabled.** Work stops with implementation, focused verification and this report.
