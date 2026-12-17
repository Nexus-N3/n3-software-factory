# Restricted Codex B3 final independent review

16 December 2026 · Final review of approved B3 corrections · Real execution disabled

## Assessment

**B3-IR-001: resolved. B3-IR-002: resolved.** Recommend owner acceptance of the B3 corrections within the independently verified offline integration scope. No further source correction is recommended. Full HTTP/browser acceptance remains outstanding and must not be inferred from these results. B3 acceptance does not authorise real Codex execution or satisfy the separate native/authenticated acceptance gates.

The corrections are proportionate: CLI status reuses shared recovery readiness, and live polling extends its existing presentation with controller-projected metadata and duration. No new approval flow, controller, endpoint, dependency or execution capability is needed. The accepted architecture was not reopened.

## Scope and evidence

Reviewed the [B3 independent review](2026-12-15-restricted-codex-b3-independent-review.md), [approved corrections report](2026-12-15-restricted-codex-b3-corrections-report.md), application instructions, requirements v0.6, implementation plan and policies. Independently inspected current source and maintained tests, particularly:

- [CLI status](../../src/engineering_harness/cli.py), shared recovery, progress, cancellation and reconciliation in [workflow.py](../../src/engineering_harness/workflow.py).
- The actual [polling script](../../src/engineering_harness/ui/static/factory.js), execution template, web approval/progress/cancellation routes, backend disablement and supervisor evidence projection.
- [CLI regressions](../../tests/test_cli.py), [execution/recovery regressions](../../tests/test_execution.py), [polling and UI integration regressions](../../tests/test_ui_refinement.py), and the relevant maintained approval, repository, workflow and document regressions.

Prior reports were review inputs, not proof of resolution. This checkout has no accessible Git baseline: `git status --short` reported “not a git repository”. Findings concern the supplied source and observed behaviour; no HEAD-based attribution or clean-checkout claim is made.

Only this final report was added to the maintained application. Additional independent tests were written under `/tmp`; tests used disposable repositories and trusted fake processes. No application source or maintained tests were modified, registered repositories inspected or modified, authenticated agents invoked, versions expanded, dependencies installed, or commit, push, merge or deployment performed. Existing historical evidence was preserved.

## Finding resolution

### B3-IR-001 — CLI status inspection — resolved

`status()` now obtains `Harness.recovery_readiness()` before its repository snapshot call. That shared projection reads stored recovery evidence, verifies live supervisor identity and checks any owner statement against both active run and execution digest. It does not inspect source. When inspection is unavailable, status returns after displaying explicitly labelled “Last recorded repository (not a current observation)” branch, HEAD and snapshot digest, together with the shared reason. Stored execution progress and evidence remain accessible.

Maintained engineering and documentation cases establish zero ordinary/native snapshot observations before valid stop confirmation, including stale run binding, changed execution evidence and live supervisor rejection. Valid confirmation permits inspection while reconciliation remains pending. Known cleanup and ordinary between-stage drift remain inspectable without another owner statement. Successful status cases cover all three workflows and preserve state bytes; operational guidance performs no repository snapshot, including on a repository-backed project.

Additional independent fixture cases used snapshot functions that fail immediately if called. They verified rejection of a wrong execution digest, repeated unknown-termination status without state mutation, and a live supervisor blocking observation even after a valid owner confirmation. Missing terminal execution evidence also withholds inspection and explains why while retaining successful informational status. Separate engineering/documentation drift cases changed disposable source, observed the warning, and confirmed byte-identical activity state and preserved changed source: status neither adopts the tree nor repairs it.

Stop confirmation remains distinct from adoption. Current reconciliation preview, reason and approval are still required; changed source invalidates adoption. Resume/replan remain blocked until reconciliation, after which fresh planning, independent plan review and invocation approval remain necessary. No extra owner action was introduced for successful execution or known cleanup.

### B3-IR-002 — Live execution metadata — resolved

Every successful running poll now includes separately labelled requested model/reasoning and reported actual model/reasoning. No requested value substitutes for missing reported metadata. Null/missing values display `unknown`; newly reported values appear on the next poll and persist when supplied by later responses.

Elapsed time comes directly from `info.elapsed_seconds`, the shared controller projection. The browser does not recalculate it from its own clock. Nullish handling preserves a known zero duration and zero token counts. Usage remains available without fabricated zero values, and the display retains only the latest ten already sanitised controller events. Supervisor source continues to bound stored events and allowlist usage fields, excluding raw tool/message/reasoning/error payloads.

The maintained Node regression executes the actual application script with DOM/fetch/timer stubs. It passed requested-versus-reported differences, unknown-to-known updates, persistence, missing execution data, zero values, usage, event bounds, fetch/HTTP/JSON errors, retry recovery and terminal cancellation transition. Polls remain sequential; terminal responses reload and return without scheduling another poll or launching a stage. Node syntax verification also passed.

Cancellation forms and exact-run endpoint validation are preserved. Maintained regressions passed stale-run rejection, supervisor-not-ready retry, monitoring/cancellation under the held execution guard, actual trusted-fake cancellation and descendant cleanup. A request still does not assert confirmed termination. Node stubs do not establish browser rendering, accessibility or actual HTTP middleware behaviour.

## Actual independent verification

Commands below ran from `engineering-harness` using the existing application virtual environment. Node was explicitly selected at `/snap/node/current/bin/node`; it reported **v20.20.2**.

```bash
/snap/node/current/bin/node --check src/engineering_harness/ui/static/factory.js

env NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -B -m pytest -q \
  tests/test_execution.py tests/test_cli.py tests/test_ui_refinement.py \
  -k 'status_respects_recovery_inspection_order or successful_status_inspection or javascript_polling_metadata' \
  -p no:cacheprovider --basetemp=/tmp/n3-b3-final-prepared-focused --tb=short

env NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -B -m pytest -q \
  --ignore=tests/test_ui.py -k 'not offline_boundary_probe' \
  -p no:cacheprovider --basetemp=/tmp/n3-b3-final-prepared-suite --tb=short
```

| Verification | Actual result |
| --- | --- |
| Node syntax check | Passed, exit 0 |
| Focused maintained regressions | **6 passed, 64 deselected in 2.14 seconds**, no skips |
| Relevant maintained regression suite | **104 passed, 1 deselected in 65.38 seconds**, no skips |
| Additional independent fixture checks | **4 passed in 1.42 seconds** |

The additional checks remain in `/tmp/test_n3_b3_final_independent.py`. Reproduction command:

```bash
env PYTHONPATH=src:tests python -B -m pytest -q \
  /tmp/test_n3_b3_final_independent.py -p no:cacheprovider \
  --basetemp=/tmp/n3-b3-final-independent-rerun --tb=short
```

Verification qualifications: the initial shell `python` resolved to another project's environment. Its broad run produced **86 passed, 8 skipped, 1 deselected in 52.31 seconds**, with missing `markdown_it` preventing UI coverage. The complete supported run above used the harness's existing `.venv` and removed those skips without installation. The same six focused cases initially passed in that shell environment in 1.96 seconds. The scratch tests initially produced **2 failed, 2 passed** because they incorrectly expected status to exit 1 when execution evidence was missing. Actual behaviour correctly withheld inspection and returned informational status with an explanation. Only that scratch assertion was corrected; the four-case rerun passed. These were test-expectation failures, not application corrections.

The supported suite covers existing single-use tickets, exact worker payload, stale settings/configuration/source rejection, explicit approval, protected scope, recovery bindings, reconciliation freshness, history/evidence and simulated workflow behaviour. Source review confirms `CodexBackend.run()` still unconditionally raises without subprocess launch; CLI and web execution also reject the real provider. Disablement regressions passed. Existing fixed specialist and context-only authority remain intact.

## Outstanding verification and acceptance recommendation

The known-stalling `tests/test_ui.py` HTTP module was excluded and not attempted. Run it in the normal prepared terminal against this source and retain actual Host/Origin/session/CSRF, guarded mutation, cancellation boundary and safe-rendering results. Direct route, template and worker tests passed here but do not verify HTTP middleware.

Actual browser verification remains outstanding for requested/reported labels, unknown-to-known updates, compact display, error/retry feedback, cancellation feedback and terminal reload, plus keyboard/focus, accessibility and desktop/narrow layout. No browser result is claimed.

The offline boundary probe was deliberately deselected. Separate native effective configuration/tool inventory, authentication separation, account model availability, CLI compatibility and individually authorised native/authenticated acceptance remain outside this review. Reviewed **0.177.1** remains the supported package; **0.177.4** acceptance is unchanged and outstanding. Successful historical B1 probes were not repeated or relabelled.

Both approved findings are resolved with proportionate changes and passing independent offline verification. Recommend B3 acceptance within that scope, recording HTTP/browser verification as outstanding. This does not constitute full UI or native acceptance. **Real Codex execution must remain unconditionally disabled.** Only the owner accepts; work stops with this report.
