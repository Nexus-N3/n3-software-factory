# Activity C — Final independent review

16 December 2026 · Independent review · Real execution remains disabled

## Recommendation

**Do not activate the provider yet.** The delegation/capability corrections and installed-package compatibility evidence are substantially supported. One confirmed acceptance blocker remains: effective project/account policy evidence is not bound to, or revalidated for, the actual invocation.

| Decision | Recommendation |
| --- | --- |
| Accept integration corrections | Accept the verified suppression, identity and compatibility-management improvements as delivered; withhold complete integration acceptance pending C-FINAL-001. |
| Owner acceptance of installed Codex assessment | The owner may accept assessment `ee6e293aa60342cdabcd61cac684545e` as the explicitly limited **0.177.4 package/adapter assessment**. Its 37 passes are supported; acceptance must not stand for execution-time policy acceptance. No owner acceptance was performed in this review. |
| Activate `factory-test / engineering / native-validation`, planning only | **Not ready** until C-FINAL-001 is resolved and independently verified, followed by owner compatibility acceptance and separate activation/invocation authority. |
| Remaining material blockers | **One: C-FINAL-001.** Actual inference acceptance belongs to the first authorised planning stage; it is not a reason to run a demonstration agent. |

## Scope and method

Reviewed the native integration acceptance and corrections reports, applicable application instructions and policies, configuration/compatibility implementation, backend preparation and transport, controller approval/snapshot handling, CLI/web controls, Settings template, maintained tests and corrected activity-bar markup/styles. Used retained native evidence rather than repeating successful native investigations. No architectural decision was reopened.

Independent verification used the existing environment, disposable fixtures and metadata reads only. No native Codex process, account diagnostic, authenticated agent or model turn was launched during this review. No dependency was installed. Registered repositories, operational compatibility records, implementation and maintained tests were not modified. The supplied workspace has no accessible Git baseline; this is a review of the present files, not a HEAD-based change attribution.

## Independent results

From `engineering-harness`:

```bash
env NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -B -m pytest -q \
  tests/test_compatibility.py tests/test_execution.py tests/test_approvals.py \
  tests/test_ui_refinement.py tests/test_cli.py -k 'not offline_boundary_probe' \
  -p no:cacheprovider --basetemp=/tmp/n3-c-final-review-tests --tb=short
```

**100 passed, 1 deselected in 66.30 seconds; no skips.** This independently covers the 23 compatibility tests together with fake transport, approval, CLI and direct UI regressions. It is not a rerun of the implementation report's broader 127-test selection or its native contract.

A read-only call to `compatibility.status()` independently verified the indexed assessment digest, current executable/package/companion identity and current contract match. Results:

- Assessment: `ee6e293aa60342cdabcd61cac684545e`; **37 checks, all recorded passed**.
- Contract: `89e5e54e8811045bb77a9389ae51acbef814c1d5e1fd655886df7dbc94e33464`.
- Status: **awaiting-acceptance**; last accepted assessment: **none**.

These are independent integrity/currentness checks on retained results, not 37 newly executed native checks.

The focused disposable reproduction is retained as `/tmp/n3_c_final_review_policy_gap.py`, with results in `/tmp/n3-c-final-review-policy-gap.json`. Reproduce with:

```bash
env PYTHONPATH=src .venv/bin/python -B /tmp/n3_c_final_review_policy_gap.py
```

It uses a synthetic package and simulated successful diagnostic result, accepts only that disposable fixture record, and never executes its fake binary. It confirms all four relevant observations: adding project MCP policy leaves the contract unchanged; the accepted compatibility binding remains unchanged; backend preparation succeeds; and the effective-policy checker would reject an enabled MCP entry. This establishes application wiring, not a new native inheritance measurement. An initial incomplete reproduction request omitted schema fields and stopped with `KeyError: transitions`; the retained driver supplies those fields and completes successfully.

## C-FINAL-001 — Execution-time policy applicability is not established

**Category: blocker for provider activation.**

Affected paths and evidence:

- `src/engineering_harness/compatibility.py:26`, `contract_digest()`: fingerprints generated synthetic profiles, code/catalog/tool contracts and metadata for three `/etc/codex` files. It does not bind the actual project's effective configuration or native account/managed-policy observations.
- `compatibility.py:249`, `run_checks()`: uses disposable repositories and an empty native home. Its `config/read` checks therefore establish those diagnostic contexts. The saved assessment contains neither the registered-project policy result nor account-policy evidence.
- `src/engineering_harness/backends.py:43`, `prepare()`, and `backends.py:58`, `_transport()`: require accepted package/contract evidence and recheck identity/binding, but do not call the effective-policy checker or otherwise establish current effective configuration for the actual cwd, native home and selected account before supervision.
- `/tmp/n3-c-registered-policy.json` and `/tmp/n3-c-native-focus.json`: contain useful successful implementation-stage observations, but are not consumed by preparation/transport or included in the assessment binding. The registered-policy summary has no execution applicability binding. Its driver confirms it was a separate no-turn RPC inspection.

**Trigger and consequence:** a project with an inherited enabled MCP server can receive a new invocation preview using an already accepted generic package assessment. Likewise, changed account/managed policy outside the three fingerprinted local files need not invalidate that assessment. The checker rejects an enabled or unknown MCP state when called, but the launch path does not call it. Strict parsing rejects unsupported fields; it does not reject a valid inherited capability. Empty `mcp_servers={}` is already known, from retained native evidence, not to clear inherited entries.

Repository snapshots still bind repository bytes and invalidate stale invocation inputs on repository drift. That protects existing approvals from changed source; it does not validate effective native policy when the new preview is constructed. Account policy and configuration outside that snapshot also remain outside that protection. A new exact-input approval is therefore insufficient to close this gap.

No unsafe effective policy is asserted for the currently registered project, and no unauthorised tool call was observed. The confirmed defect is the missing applicability gate: previously successful policy observations cannot establish the state at execution time. Public execution disablement currently prevents exposure.

**Required disposition:** retain the existing architecture and add a focused fail-closed applicability check for the actual invocation context before any model turn. Bind the relevant redacted effective-policy evidence to the invocation approval, and reject/recheck stale or unknown policy before transport. Include account/project/managed composition and capability suppression, using an exec-applicable diagnostic path or an explicitly verified loader relationship. Do not copy credentials, silently override mandatory policy, or repeat the full native matrix. Verify that unsafe initial project policy blocks preparation and subsequent relevant policy changes block launch. This review implements no correction.

## Assessment of the remaining scope

| Area | Finding |
| --- | --- |
| Delegation and unnecessary capabilities | Explicit `agents.enabled=false`, both multi-agent disables and `image_generation=false` are present. Retained native inventories omit collaboration/model-listing routes; apps/plugins/hooks/web/image viewing remain disabled. Independent regressions pass. Execution-time applicability is subject to C-FINAL-001. |
| Inheritance and fail-closed checks | `_effective_config()` rejects widened filesystem/network/environment, legacy sandbox substitution, enabled/unknown MCP, delegation and image generation. Retained native merge and exec user-exclusion controls support the loader distinction. The checker itself is useful; its invocation applicability is incomplete. |
| Actual 37-check assessment | The count is substantive: 3 interface/catalog checks, 5 configuration/tool/profile checks for each of 3 roles, 20 patch/filesystem boundary checks, and 2 negative/preservation controls. Positive scratch/source controls and concrete protected targets distinguish denial from general startup failure. Adequate limited package evidence; insufficient by itself for actual project/account acceptance. |
| Executable/package/companions | Canonical resolved entrypoint, manifest version and hashes, executable device/inode/hash, platform metadata and companion hashes are recorded. Linked manifests/companions and missing layout-1 companions are rejected. Current installed identity matches retained evidence. No confirmed identity blocker found. |
| Explicit acceptance and evidence integrity | Assessment digest is verified against the separate index; acceptance requires a reason and explicit CLI/UI statement. New failed/incomplete results, changed evidence and stale assessments are rejected. This is local integrity within the accepted single-user trust model, not an externally signed attestation. |
| Subsequent upgrades and stale invocation approvals | Detection follows the installed selection without a release literal. Maintained synthetic 0.177.5 tests pass; no actual 0.177.5 compatibility is claimed. Binary/manifest/contract changes invalidate acceptance, and transport rejects changed selection even if the old executable remains. Invocation requests include the compatibility binding. Policy coverage remains the exception in C-FINAL-001. |
| Role-specific repository authority | Planning/review/documentation remain read-only, implementation/correction retain accepted repository-directory write authority, and guidance has no repository grant or shell/session tools. Git/environments remain read-only, sensitive paths denied, scratch writable and repository instructions preserved. Retained helper evidence supports these boundaries without inference-issued coverage claims. |
| Native authentication separation | Provider uses the native ChatGPT home; model commands use scratch HOME, no inherited environment and disabled networking. No API-key/login fallback is introduced. Retained synthetic auth/proc evidence supports the command boundary. Account/model-list metadata remains historical, potentially cached evidence; entitlement/quota and actual inference remain unproved. |
| CLI/UI compatibility controls | Equivalent explicit verification/status/acceptance operations exist; mutating routes use the guard and existing CSRF middleware. GET status reads do not launch diagnostics. Direct route/template tests pass. Public backend, CLI, web launch and readiness remain disabled. |
| Corrected activity bar | Three groups, collapsed invocation disclosure, associated Preview form, responsive override layout, secondary actions and sticky styling remain present. Independent UI refinement tests pass. Prior six-scenario browser results are retained implementation evidence, not a fresh browser result. No confirmed regression found. |

The native absent-deny-target write-profile limitation remains recorded. It requires target-specific verification before a genuine write stage and does **not** materially prevent the first read-only planning stage. Actual requested model/reasoning execution, fresh ephemeral inference, structured output, terminal events and usage can appropriately be established by that genuine planning invocation once its prerequisites are met; missing reported metadata must remain unknown.

## Outstanding verification and stopping point

Complete HTTP/middleware acceptance remains outstanding: `tests/test_ui.py` was not run here. The offline boundary probe remains deliberately deselected. Direct route tests do not establish HTTP acceptance. Relevant owner browser acceptance of Settings and the refreshed activity action bar also remains outstanding; historical static browser evidence is preserved, without claiming complete live HTTP/browser acceptance. UI-driven real execution retains its separate acceptance gate; these limits do not justify another native investigation or a demonstration agent.

After C-FINAL-001 is resolved, review only the focused applicability correction and its evidence. Then obtain the owner's limited compatibility acceptance and separate authority for the single read-only planning invocation, using the existing activity/baseline and exact-input approval. Stop after the result and terminal source/Git verification. Later write stages and workflow closure remain separately gated.

**This review stops with this report. Real execution remains disabled. No real compatibility acceptance, registered-repository modification, commit, push, merge or deployment occurred.**
