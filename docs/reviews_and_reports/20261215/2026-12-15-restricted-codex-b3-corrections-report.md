# Restricted Codex B3 approved corrections

15 December 2026 · Focused integration corrections · Real execution disabled

## Correction summary

Implemented the two owner-approved findings from the [B3 independent review](2026-12-15-restricted-codex-b3-independent-review.md). The remaining accepted B3 implementation and corrected B2 foundation are retained. This report records implementation verification; it is not an independent final acceptance review.

### B3-IR-001 — CLI status inspection ordering

CLI activity status now calls the existing shared `recovery_readiness()` before observing repository source. If shared recovery rules prohibit inspection, status presents the last recorded repository branch, HEAD and snapshot digest, labels them as stored rather than current, and explains the shared reason observation is unavailable. Existing stored execution progress, outcomes, changed paths and evidence locations remain visible.

Unknown termination without a valid bound stop statement, changed execution evidence invalidating that statement, and a live supervisor all prevent source observation. The CLI does not implement a separate cleanup decision or infer safety from status labels. It reuses the same readiness decision as repository reconciliation.

Normal successful status, known cleanup, valid stop confirmation and ordinary between-stage drift retain repository observation. The shared formatter serves engineering and documentation CLI commands; operational guidance retains its context-only behaviour and performs no repository snapshot. No new owner action was introduced for successful execution. A status observation does not adopt source: the separate stop-confirmation and reconciliation approval sequence remains required where applicable.

Reviewed other presentation status paths for this specific defect. CLI project/recent views use shared state handling, which retains the accepted conservative interruption rules. Web dashboard/project/activity status and progress use stored records; activity repository information is explicitly labelled as a recorded snapshot. The activity readiness check retains repository eligibility/fixture checks, not source snapshot enumeration. No second presentation-layer source snapshot call requiring correction was found. No web/controller change was needed.

Focused regression cases exercise engineering and documentation failure status with counters around both ordinary and native source snapshot readers. They establish zero observations before valid confirmation, stored-evidence output, unchanged activity state, rejection of an invalid binding, inspection after valid confirmation while adoption remains pending, invalidation by changed execution evidence, rejection while a supervisor is live, and ordinary drift without another stop statement. Separate successful-status cases cover all three CLI workflows, including context-only guidance.

### B3-IR-002 — Live execution metadata presentation

The existing JavaScript poller now displays requested model/reasoning and separately labelled reported actual model/reasoning on every successful running update. Values that arrive after initial rendering become visible and remain visible in subsequent updates. Missing values display `unknown`.

The compact existing JSON display also retains execution state, available token usage, and the latest ten already sanitised controller events. Elapsed duration now uses the existing endpoint's `elapsed_seconds`, avoiding dependence on the browser's clock. A known zero duration or token count remains zero. Terminal responses retain the existing reload-and-return behaviour; errors retain retry, and cancellation controls and endpoint behaviour are unchanged.

No endpoint, execution metadata model, browser framework, production dependency or monitoring service was added. A focused pytest case runs the actual maintained script in the already installed Node runtime with small DOM/fetch/timer stubs and built-in Node assertions. It exercises unknown metadata, requested-versus-reported differences, metadata arriving later, persistence across updates, token usage, bounded events, missing execution data, fetch/HTTP/JSON errors, retry recovery and terminal cancellation transition. It does not claim browser or HTTP middleware verification.

## Changed files

- [`src/engineering_harness/cli.py`](../../src/engineering_harness/cli.py): shared readiness check and stored repository explanation before live status inspection.
- [`src/engineering_harness/ui/static/factory.js`](../../src/engineering_harness/ui/static/factory.js): requested/reported metadata and shared elapsed-duration projection.
- [`tests/test_execution.py`](../../tests/test_execution.py): two parametrised failure/recovery status cases using maintained trusted fake fixtures.
- [`tests/test_cli.py`](../../tests/test_cli.py): three successful-status workflow cases.
- [`tests/test_ui_refinement.py`](../../tests/test_ui_refinement.py): actual-script polling/lifecycle regression using optional installed Node. `NODE_BINARY` can select an existing executable; absent or non-starting optional runtime is reported as a skip.
- This corrections report.

No application controller, web middleware/routes, templates, policies, provider guard, model catalog, accepted CLI versions, dependencies or historical reports were changed. The supplied checkout has no accessible Git baseline; no HEAD-based diff or clean-checkout claim is made.

## Actual verification

Commands ran from `engineering-harness` using the existing prepared environment. Tests used disposable local repositories and trusted fake processes only.

| Check | Actual result |
| --- | --- |
| `/snap/node/current/bin/node --version` | `v20.20.2`; the installed runtime starts directly without host changes. |
| `/snap/node/current/bin/node --check src/engineering_harness/ui/static/factory.js` | Passed, exit 0. |
| Focused pytest command below | **6 passed, 64 deselected in 2.65 seconds.** |
| Final supported regression command below | **104 passed, 1 deselected in 75.15 seconds.** Includes the polling test with its runtime-start check. |
| In-memory `ast.parse` of changed Python source/tests | Passed for all four changed Python files. |

Focused command:

```bash
env NODE_BINARY=/snap/node/current/bin/node python -B -m pytest -q \
  tests/test_execution.py tests/test_cli.py tests/test_ui_refinement.py \
  -k 'status_respects_recovery_inspection_order or successful_status_inspection or javascript_polling_metadata' \
  -p no:cacheprovider --basetemp=/tmp/n3-b3-corrections-focused --tb=short
```

Final supported regression command:

```bash
env NODE_BINARY=/snap/node/current/bin/node python -B -m pytest -q \
  --ignore=tests/test_ui.py -k 'not offline_boundary_probe' \
  -p no:cacheprovider --basetemp=/tmp/n3-b3-corrections-suite --tb=short
```

The final run includes existing approval, configuration, single-use ticket, exact-worker selection, progress/cancellation, recovery ordering, reconciliation freshness, history/evidence, document navigation and simulated workflow regressions. Direct route/worker/template tests remain distinct from HTTP middleware tests.

The known-stalling HTTP module was excluded and not attempted. The offline boundary probe was deliberately deselected; successful B1 probes and obsolete exact-file investigations were not repeated. Previous implementation-stage, independent-review and owner-provided results remain their authors' evidence; none was relabelled as a result of these corrections.

## Preserved controls and remaining verification

The accepted persistent registered working tree architecture, shared controller, single-use approvals, fixed specialist authority, revision/configuration binding, exact-run cancellation, bounded sanitised evidence and separate owner stop/adoption decisions remain intact. Source inspection does not perform repository adoption. Fresh planning, independent plan review and invocation approval remain required after reconciliation. No automatic repair, rollback or progression was added.

Real Codex execution remains unconditionally disabled. No authenticated invocation, registered target modification, historical activity mutation, native acceptance, version expansion, dependency installation, host security change, application commit, push, merge or deployment occurred. Fixture history/processes are maintained disposable test infrastructure.

Outstanding owner/final verification:

1. Independently review the two corrections and their regression evidence.
2. Run maintained HTTP tests in the normal prepared terminal, for example `python -m pytest -q tests/test_ui.py`, retaining actual Host/Origin/session/CSRF, guarded mutation and safe-rendering results. No HTTP acceptance is claimed here.
3. Check actual browser display and accessibility: requested/reported labels, unknown-to-known updates, retry/recovery, cancellation feedback and terminal transition, with compact layout preserved. Node execution verifies script logic with stubs, not real DOM/layout, browser fetch or accessibility behaviour.
4. Retain all separate native configuration, enabled tool inventory, authentication separation, account model availability, CLI version compatibility and individually authorised native/authenticated acceptance gates. Reviewed 0.177.1 remains the only supported package; 0.177.4 acceptance is unchanged and outstanding.

Both approved corrections are implemented and pass supported verification. Work stops with this report; no scope expansion or real execution enablement is authorised by these results.
