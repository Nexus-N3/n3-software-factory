# Restricted native provider activation

16 December 2026 · Owner-authorised activation · No genuine model turn performed

## Result

**Ready for the owner to preview and explicitly approve the first genuine planning invocation through the existing UI.** Restricted native execution is enabled only for:

| Field | Admitted value |
| --- | --- |
| Project | `factory-test` |
| Activity type | `engineering` |
| Activity | `native-validation` |
| Stage / specialist | `planning` / `planner` |
| Authority | Existing read-only repository profile |
| Repository / cwd | Existing canonical registered `factory-test` root |

The actual activity remains **awaiting planning, zero runs**. Its sealed requirements and state are unchanged. No genuine invocation, account diagnostic or model turn was initiated during implementation.

## Activation changes

`workflow.py` now provides the narrowly scoped production dispatcher and `RestrictedCodexBackend`, a small dispatch guard over the existing reviewed `CodexBackend`. It admits the exact activity/stage/role/authority/repository tuple before preparation and again before execution, then delegates to the existing preparation and transport. The original base provider remains closed for unactivated callers; supported UI/CLI dispatch selects the restricted provider.

The controller also refuses further genuine execution after any native attempt is recorded for the activity. Completing planning advances the recorded workflow state to awaiting plan review, as before, but native plan review and all later stages are blocked. Replanning does not grant another native attempt. Failed attempts retain the existing failure/recovery evidence and require separate authority before another genuine attempt. There is no automatic progression, specialist launch or retry.

Activity-specific readiness checks the restricted scope, canonical fixture eligibility, awaiting/recovery state, prior native attempts and current accepted compatibility. It remains a metadata-only projection; actual policy and repository inputs are validated by preview and launch. Both CLI and UI use the same production dispatcher and existing exact-input approval mechanism.

The UI now permits a genuine planning preview and one-use approval ticket in the admitted scope. The worker reconstructs the request and compares its digest against the ticket before calling the existing controller. Forged provider fields cannot change the bound payload. CLI preview and interactive `APPROVE` are enabled under the same restriction; noninteractive invocation remains denied. Outside the admitted scope, genuine preparation/execution is blocked and readiness explains why.

Provider labels, Settings and approval wording now identify restricted genuine planning accurately. The corrected activity action-bar groups, form association, disclosure, CSS and JavaScript are preserved; no unrelated UI redesign was undertaken. README and onboarding describe the restricted path.

The following reviewed mechanisms remain unchanged: native configuration builder, effective-policy checker, executable/package/companion identity, compatibility evidence and acceptance, transport/supervisor, authentication separation, structured result validation and repository protection. Controller baseline/drift checks, monitoring, cancellation, failure evidence and recovery remain active. Model/reasoning defaults are inherited through the existing settings mechanism; no defaults or invocation overrides were changed.

## Compatibility acceptance

The native adapter and compatibility-contract source files were deliberately left unchanged. Activation is an application dispatch restriction, not a change to native flags, tool permissions, policy diagnostics or transport. The preserved compatibility fingerprint remains:

```text
cab2a8e58896b94c1a27c660ff744ac5a0469d12bcec77c3d06d254b26270e21
```

Read-only status before and after activation confirms:

- Installed Codex: **0.177.4**.
- Current assessment: **`fcc3159db43d4ca38cd6a104a7ed3fb6`**.
- Result: **37/37 recorded checks passed; explicitly owner accepted; status approved**.
- Compatibility index: byte-for-byte unchanged.

No assessment was rerun, migrated or accepted on the owner's behalf. A new compatibility acceptance is **not required for this activation update**. Future identity/contract changes still use the existing verification and acceptance gates.

## Actual verification

All execution tests used trusted fake executables, synthetic native metadata and disposable repositories. They exercised the production restricted dispatcher and inherited reviewed transport; they did not substitute a broader production execution path.

| Verification | Actual result |
| --- | --- |
| Initial activation/compatibility/CLI selection | **76 passed in 14.20 s** |
| Focused existing recovery regression after test-fixture adjustment | **1 passed in 0.98 s** |
| Final complete maintained suite, including HTTP and offline boundary tests | **185 passed, 1 warning in 91.47 s; no skips** |
| Running UI activity GET | Restricted read-only planning available |
| Running UI Settings GET | Current compatibility approved; restricted activation notice |
| Actual operational state / requirements / compatibility index | All unchanged; zero recorded runs |

Final full-suite command, from `engineering-harness` in the existing prepared environment:

```bash
env NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -B -m pytest -q \
  -p no:cacheprovider --basetemp=/tmp/n3-activation-complete --tb=short
```

The single warning is the existing Starlette/httpx dependency deprecation. No dependencies were installed or changed.

Maintained activation coverage demonstrates:

- Authorised planning preparation and one explicit approval produce the required fake reports/evidence, preserve source/Git, and stop at awaiting plan review.
- Other projects, repositories, activities, activity types, stages, roles, authorities and working directories are blocked before policy diagnostics/transport.
- A recorded native attempt prevents another attempt, including after replan.
- Missing approval, stale inputs, missing compatibility acceptance, executable changes, repository drift and post-approval policy changes remain blocked.
- UI and CLI show admitted readiness, inherit model/reasoning defaults, and use the existing explicit approval. The HTTP test checks CSRF, explicit approval, one-use ticket replay rejection and later-stage rejection. Worker payload binding ignores forged provider fields.
- Existing simulated workflows continue normally, alongside the maintained transport, approval, role, recovery and UI regressions.

An intermediate supported-suite selection had 172 passes and one failure: a legacy demo-activity recovery test expected to reach drift detection through a provider selection now rejected by the narrow scope guard. That recovery test now explicitly uses its trusted fake provider; production dispatch remains restricted. The final complete suite above passed.

The focused HTTP test timed out after 25 seconds inside the nested command sandbox. The complete final suite ran in approved ordinary-host execution and passed that HTTP test and the existing middleware suite. Host security settings were not changed. The successful B1 native command matrix and complete native compatibility investigation were not repeated.

## Running UI

The existing local UI was gracefully restarted after verification to load the activation code, using the same workspace and loopback port. No activity was running. The restarted UI was checked using **GET requests only**; no real preview, ticket or approval was created.

- Activity: [factory-test / engineering / native-validation](http://127.0.0.1:8765/projects/factory-test/engineering/native-validation).
- UI process at handover: **442459**.
- Local log: `/tmp/n3-restricted-factory-ui.log`.
- Reload/check evidence: `/tmp/n3-restricted-factory-ui-reload.json`.
- Final compatibility/readiness/record-integrity evidence: `/tmp/n3-activation-final-status.json`.

The UI is the existing user-started local server; no service or background monitoring subsystem was installed. If needed, stop this UI process with `kill -TERM 442459`.

## Initiating the first genuine planning invocation

1. Refresh the activity page linked above. The restart invalidated old browser preview tickets; begin with a fresh page.
2. Select **Restricted Codex · read-only planning available**. Leave model/reasoning overrides at their inherited defaults.
3. Choose **Preview next action**. This performs actual-context native policy validation and repository/baseline checks. A failed check blocks execution; do not bypass it or implicitly adopt drift.
4. Review the sealed requirements, canonical repository, `planning / planner / read-only`, selected model/reasoning, expected reports, execution limits and exact approval inputs. The page identifies this as **genuine read-only Codex planning**.
5. Enter **`APPROVE`** and choose **Approve and run once**. The worker revalidates the bound request; transport rechecks compatibility/identity and actual policy before supervision.
6. Monitor the activity execution panel. **Request cancellation** remains available; termination and any recovery must be established through the existing evidence and controls.
7. Review the planning deliverables, terminal execution evidence, available usage metadata and source/Git verification. Stop there. Native plan review and subsequent stages remain disabled until separately authorised.

Actual model/reasoning entitlement, genuine structured output, terminal events and usage remain to be established by this owner-initiated invocation. Unreported actual metadata remains unknown. No write stage or other repository is authorised, and an initial failed attempt does not authorise an automatic retry.

Work stops with the application ready for that owner action. No registered target repository, activity requirements, existing activity state or compatibility acceptance was modified. No genuine model turn, dependency installation, commit, push, merge or deployment occurred.
