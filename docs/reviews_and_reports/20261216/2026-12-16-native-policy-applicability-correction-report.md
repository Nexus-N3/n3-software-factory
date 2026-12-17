# C-FINAL-001 — Native policy applicability correction

16 December 2026 · Focused implementation and verification · Real execution disabled

## Resolution and recommendation

**C-FINAL-001 is corrected in the implementation and passes focused verification.** Invocation preparation now validates effective native authority in the actual invocation context. Its redacted evidence participates in the existing approval digest, and transport performs a fresh policy check before supervision. Changed, unsafe or unknown policy prevents a model turn.

Recommend focused acceptance of this correction, followed by separately authorised activation for the single read-only planning stage of `factory-test / engineering / native-validation`, after current compatibility verification and explicit owner compatibility acceptance. No further general development or authenticated demonstration invocation is indicated by these results. This is implementation-stage evidence, not a new independent-review acceptance.

**Activation is not authorised or performed by this report.** Public backend, CLI, web and readiness execution guards remain disabled. The previous compatibility assessment is intentionally stale after this source update; it has not been migrated or accepted. The normal current compatibility record and owner decision remain prerequisites.

## Implementation

Changes are confined to:

- `src/engineering_harness/compatibility.py`: invocation-specific policy/context evidence, a conservative exec/RPC loader relationship check, and diagnostic-only requirements RPC support.
- `src/engineering_harness/backends.py`: preparation binding, fresh pre-transport validation, post-diagnostic compatibility/identity freshness check and elapsed-time measurements outside approval data.
- `src/engineering_harness/workflow.py`: reuse of just-approved policy evidence during the immediate input reread, subject to unchanged invocation context.
- `tests/conftest.py`, `tests/test_compatibility.py`, `tests/test_execution.py`: focused regression coverage and explicit synthetic native-metadata fixtures for existing fake transport tests.
- `docs/onboarding.md` and this report.

The role configuration builder, repository authority model, supervisor, invocation approval mechanism and compatibility-assessment architecture remain in place. No settings subsystem, service, isolation layer, background monitor, additional owner approval or live-enable setting was introduced. Activity-bar markup, CSS and JavaScript were not changed.

### Actual-context policy validation

The checker rebuilds the fixed specialist configuration and rejects any mismatch. It runs one short-lived native RPC diagnostic session with the selected executable, actual working directory, exact role restrictions, model/reasoning selection and native provider environment/authentication home. It sends:

1. `account/read` with `refreshToken=false`.
2. `config/read` for the actual cwd, including native layer metadata.
3. `configRequirements/read`.
4. `account/read` with `refreshToken=false` again.

The existing `_effective_config()` verifies the selected filesystem profile, networking, environment, provider/login selection and capability disables. Additional checks require the selected model/reasoning and approval policy, known managed-requirements response, and a stable native ChatGPT user/workspace routing identity across the diagnostic. Unknown identity or configuration blocks preparation. Account listing is not treated as inference entitlement.

Evidence contains a deterministic invocation-context digest, hashed account/routing identity, native configuration-layer source types and opaque identity/version fingerprints, a requirements digest and a verified-restrictions marker. It retains no account name/email, raw account identifiers, credentials, raw configuration/layer bodies or raw requirements. The factory never opens authentication files. Diagnostic errors do not include raw native configuration/parser values.

### Exec applicability

Normal app-server loading is **not** assumed identical to exec. The retained tagged 0.177.4 source establishes the common native loader/managed-startup path and the specific difference: exec supplies `ignore_user_config` and ignores user/project executable rules. Relevant source is retained under `/tmp/n3-activity-c-source/codex-rust-v0.177.4/codex-rs/`:

- `exec/src/lib.rs`: `LoaderOverrides`, bootstrap/cloud loading and `ConfigBuilder` construction.
- `config/src/loader/mod.rs`: user-layer exclusion, shared system/cloud/project composition, trust discovery and managed precedence.
- `app-server/src/config_manager.rs` and `config_manager_service.rs`: managed startup, effective configuration and exact-requirement application.
- `app-server/src/config_layer.rs`: native layer/version projection.

The new relationship check accepts authority-bearing inherited fields only where their keys are fully covered by the explicit invocation overrides. It permits presentation/personality settings and simple user trust entries. It examines **all discovered layers, including disabled project layers**: trust differences cannot conceal an unmasked permission entry or an enabled/unknown MCP capability. Unknown layer/feature/discovery/provider routes fail closed. Nonempty inherited hooks also fail closed. It does not implement TOML merging, trust a project, remove repository instructions or edit mandatory managed settings.

This establishes equivalent required authority for the admitted configuration surface, rather than claiming that both loaders produce byte-identical complete configurations. The native tests below exercise both a safely masked project feature and an unsafe inherited MCP entry. Unsupported configuration relationships require targeted verification, not silent admission.

### Approval and transport

Preparation includes the policy evidence in `request.execution.policy`, already covered by the controller's request digest. There are no timestamps or timing values in that evidence, so unchanged policy produces identical approval inputs.

The controller still rereads repository state, settings, compatibility and other invocation inputs immediately after owner approval. That reread reuses only the just-approved policy evidence and checks its context against the rebuilt configuration; it does not start a redundant third native diagnostic. Transport then obtains fresh evidence and requires exact equality before creating transport files or entering supervision. It also rechecks accepted compatibility/current executable identity after the diagnostic interval. An unchanged successful invocation therefore needs **two policy diagnostic sessions**, not the 37-check compatibility assessment, and retains the existing single invocation approval.

Account/workspace changes, native layer/version changes, managed-requirements changes, cwd/configuration changes and unsafe effective restrictions invalidate applicability. Repository baseline/drift checks, executable/package/companion identity checks and compatibility acceptance bindings remain enforced. Policy failure does not adopt repository state, retry or advance the workflow.

## Actual verification

Final maintained verification, using the existing prepared environment:

```bash
env NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -B -m pytest -q \
  --ignore=tests/test_ui.py -k 'not offline_boundary_probe' \
  -p no:cacheprovider --basetemp=/tmp/n3-policy-regression-complete --tb=short
```

**152 passed, 1 deliberately deselected in 81.82 seconds; no skips.**

Focused regressions cover valid deterministic preparation; unsafe initial project MCP; enabled and unknown inherited MCP; account/workspace, managed-layer, requirements, project, cwd and configuration drift after approval; unchanged policy reaching only fake supervision; bound-context reuse without another diagnostic; unknown account/layer/requirements/feature/discovery state; disabled-layer authority widening; account change during diagnostics; executable replacement during diagnostics; and unchanged planning, implementation and context-only authority. The RPC allowlist rejects thread/turn/login methods before starting a process. Existing approval, recovery, transport, CLI and direct UI/action-bar regressions remain passing.

The final native driver is `/tmp/n3_policy_applicability_native.py`; redacted results and final source hashes are in `/tmp/n3-policy-applicability-native.json`. From `engineering-harness`:

```bash
env PYTHONPATH=src .venv/bin/python -B /tmp/n3_policy_applicability_native.py
```

It uses disposable repositories/scratch and the existing native ChatGPT context through metadata RPCs, never authentication-file inspection. Final results:

| Native check | Actual result |
| --- | --- |
| Valid planning configuration in actual native account context | Passed |
| Repeated unchanged policy evidence | Identical |
| Project `multi_agent_v2=true`, masked by explicit invocation disables | Accepted with required restrictions; changed layer evidence invalidated the previous approval |
| Project MCP entry with `enabled=true` | Rejected, including the inherited/disabled-layer route |
| Synthetic maintained source | Unchanged |
| RPC method trace | Only the four diagnostic methods listed above; no thread or model turn |

The nested command sandbox could not initialise the first native RPC session. Focused native verification used approved ordinary-host execution; no host security settings were changed. The final native run records SHA-256 hashes for the three changed application source files. It does not claim verification against the registered target repository; the implemented gate performs that validation when its genuine preview is prepared.

An initial focused test run exposed an aliased synthetic account-response fixture and finished with 87 passed, 1 failed, 1 deselected. The fixture now returns independent responses so the account-race test exercises the intended difference. An intermediate broader run finished with 149 passed, 1 failed, 1 deselected while source fingerprints changed during the run, correctly making its synthetic compatibility assessment stale. The completed final run above supersedes both. Earlier B1 and 37-check native results remain historical evidence; neither investigation was repeated here.

## Measured validation overhead

Final native measurements cover the actual policy function used by preparation and transport, including native startup, account/configuration/requirements RPCs, checking and cleanup:

| Incremental operation | Actual elapsed time |
| --- | ---: |
| Preparation policy validation | **1.180 s** |
| Fresh pre-transport policy validation | **1.417 s** |
| Safe changed-project validation | 1.375 s |
| Unsafe inherited-MCP rejection | 1.151 s |

The first two policy checks total **2.597 s**. The immediate approval input reread adds no native diagnostic. A separate local metadata timing measured `compatibility.status()` at **0.423 s**, representing the main component of the additional post-policy compatibility/current-identity check; evidence is `/tmp/n3-policy-applicability-metadata-timing.json`. That measurement used the currently stale compatibility record, not a successful owner-accepted transport. It is not a measurement of complete live invocation latency, and timings will vary with native startup/policy availability and filesystem caching.

Backend policy timings are kept outside the deterministic approval evidence. A failed or slow diagnostic blocks the invocation; it does not fall back to old policy or relax restrictions.

## Remaining limitations and activation prerequisites

The shared-loader relationship is deliberately bounded. Inherited routes or unmasked configuration outside the admitted surface fail closed, even if an owner might later establish that they are harmless. Native account/workspace routing metadata must be available; older or incomplete diagnostic surfaces are rejected. Native token refresh is not requested; ordinary native managed-policy loading remains responsible for obtaining applicable policy or reporting failure.

Validation is an immediate pre-transport observation, not an atomic freeze of external account policy across separate native processes. No background lock or service is added. Concurrent policy/account changes after the final check remain subject to native startup enforcement; this report does not claim an atomic remote-policy guarantee. The supported local single-owner procedure should keep account and policy changes outside an approved invocation.

The code update changes the preserved compatibility-contract fingerprint. Read-only status now reports **verification-required**, with no current assessment and no last owner acceptance. Historical assessment `ee6e293aa60342cdabcd61cac684545e` remains intact. Obtain a current result through the existing routine verification procedure and explicit owner acceptance before activation; no freshness bypass or automatic acceptance was introduced. This is a one-time consequence of the factory code update, not a compatibility assessment on every invocation.

Actual model/reasoning entitlement, fresh ephemeral inference, structured report acceptance, terminal events and usage remain for the separately authorised genuine planning stage. Target-specific write acceptance and the known native absent-deny-target write-profile limitation remain separately gated and do not prevent that read-only objective.

Complete HTTP/middleware verification and relevant owner browser acceptance remain outstanding. `tests/test_ui.py` was excluded and the offline boundary probe was deliberately deselected. Direct route/template tests and retained browser evidence do not replace those checks; UI-driven real execution retains its separate acceptance condition.

Recommend proceeding through focused correction review, current owner compatibility acceptance and explicit activation authority for **only** the existing planning stage. Its actual-context policy gate must pass normally; do not substitute the disposable diagnostic evidence for it. Stop after the genuine planning result and terminal source/Git verification for owner review.

**Work stops with this correction, verification and report.** Real execution remains disabled. No registered target repository, operational compatibility record or owner acceptance was changed. No authenticated agent/model turn, dependency installation, commit, push, merge or deployment occurred.
