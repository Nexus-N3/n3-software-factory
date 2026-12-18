# OA-13 / OA-14 corrections — 18 December 2026

## OA-13: established cause and correction

Both the native failure handler and same-stage recovery preview restricted eligibility to `invalid-response` and `specialist-contract-violation`. Pending-22 instead has controller classification `provider-or-transport` and transport outcome `cancelled`. It therefore failed the classification check despite verified safe execution and repository evidence. The failure handler also classified this unchanged write invocation as requiring reconciliation.

The existing recovery mechanism now considers cancelled, timed-out, provider/transport-failed and other unsuccessful outcomes already defined by the transport contract (unexpected exit, authentication/configuration failure or mismatch, invalid/incomplete events, output limit). Rejected-response recovery remains supported. Unknown/interrupted execution without established cleanup remains restricted.

Recovery still verifies original request digest and recorded invocation approval, stage/activity identity, stopped supervisor, completed cleanup, matching transport/outcome records, absent engineering outcome, unchanged recorded source/Git evidence, a fresh matching repository snapshot, retained report hashes and applicable reviewed process compatibility. The existing bound preview and Manager rationale/explicit approval preserve the stage, plan, reports, findings and Git preparation. Recovery neither replays output nor launches an invocation. Repository changes, uncertain termination and inconsistent evidence retain reconciliation restrictions. Existing controller/CLI action names (`recover-response`) remain compatible; UI wording now describes unsuccessful executions and distinguishes conditional reconciliation from same-stage recovery.

## OA-14: established cause and correction

The supervisor parsed error messages/codes transiently for failure classification, but `project_event` retained only event type/time for native `error` and `turn.failed` events. Raw stdout was not retained. Private native diagnostics retained the last agent message and bounded stderr, not native error payloads. Consequently neither live progress nor completed execution evidence could show the discarded fields.

The existing event projection now allowlists bounded, redacted error messages, code/category/type and explicit terminal/recoverable/retry flags, including associated item errors. Relative event time and available item context remain attached. Progress, transport and completed execution records retain these projections. The execution panel renders them as escaped text during polling and after completion, with an explicit unknown terminal classification where unavailable. Legacy events without descriptions say so. No decoding or raw-stream access is required.

`turn.failed` establishes a failed native turn; an explicit terminal error flag is respected. An unclassified `error` alone does not establish a terminal outcome. Execution can remain running, later complete, exit unsuccessfully, time out or be cancelled. Aggregate output limits, the 200-event retained window, 40-event visible window, text bounds, redaction and private message/reasoning boundaries remain in place. No retry or configuration changes were introduced.

## Pending-22 evidence: confirmed facts and limits

Read-only inspection of the actual retained invocation confirmed implementation/scoped-write authority, a valid request digest and matching recorded approval, `cancelled` transport, `provider-or-transport` controller, null engineering outcome and completed cleanup. The supervisor identity is no longer active. Recorded changes and cumulative changes are empty; Git is unchanged. The retained post-execution snapshot equals the approved invocation baseline and a fresh target snapshot. Reviewed process digest and retained artifact hashes match. PR-001 remains resolved by pending-10, PR-002 by pending-18; Git preparation is recorded.

The retained error event is only `error` at +39.969 seconds. Execution ended through cancellation at approximately +280.87 seconds. The initial command completed with exit code zero; its output includes a Bash startup permission denial. That observation does not identify the later native error. Private diagnostics contain the initial 122-byte agent message and 453-byte noninteractive approval warning. The warning was also reported in successful earlier invocations. Neither observation establishes causation, and no material execution-configuration defect is established. Authentication, approval, permissions, sandbox and provider settings were left unchanged.

The original native error description/category was never retained by this implementation and cannot be recovered from the available invocation evidence. Whether that original event supplied a description is unknown. The correction improves future evidence; it does not reconstruct historical information.

## Files and validation

Changed production files:

- `src/engineering_harness/workflow.py`: eligibility, preview consistency and recovery wording.
- `src/engineering_harness/execution.py`: diagnostic projection and separation of error reports from terminal failures.
- `src/engineering_harness/ui/templates/activity.html`, `preview.html`, `macros.html`: recovery and error presentation.
- `src/engineering_harness/ui/static/factory.js`: live diagnostic rendering.

Regression coverage uses existing fixtures and trusted local fake providers only, including a disposable reproduction of pending-22's no-response evidence structure. `tests/test_operational_acceptance.py` covers unsuccessful write-stage recovery, preserved engineering/Git state, legacy recovery, explicit UI approval and separately approved execution, plus rejected unsafe/inconsistent evidence and escaped completed diagnostics. `tests/test_execution.py` covers actual local supervision of nonterminal errors, terminal failures, cancellation, sensitive data and output/event bounds; existing uncertain-cleanup fixtures now explicitly model uncertainty. `tests/test_activation.py` retains explicit legacy reconciliation presentation coverage. `tests/test_ui_refinement.py` covers live diagnostic rendering and continued running status with the maintained Node DOM fixture. Existing rejected-response coverage is retained.

Final complete regression command: `NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q` — **351 passed, 1 warning in 297.97 seconds**, no skips. The warning is the installed Starlette/httpx TestClient deprecation. The full suite includes all focused recovery, diagnostic, live JavaScript rendering and existing rejected-response regressions. The initial sandbox run stalled at a local HTTP test and was stopped; the complete successful run used approved execution outside the sandbox. An earlier complete run found one legacy fixture expectation (350 passed); that fixture was corrected and the entire suite rerun. `git diff --check` passes.

## Supported Manager actions after loading the corrected Factory

1. Open **factory-acceptance → Engineering → csv-inspector**. Inspect the retained cancelled implementation execution.
2. Select **Review recovery of current stage** in **Recover current stage**. Review pending-22, implementation stage, outcome, termination/repository verification, process baseline and preservation effect. A fresh preview must still pass all checks.
3. Enter a recovery rationale, type **APPROVE**, and select **Authorise recovery of current stage**. This records recovery only and returns the activity to implementation readiness, preserving its reviewed plan, findings and Git preparation.
4. Separately select Codex and request the implementation invocation preview. Review the current authority/settings and explicitly approve **Approve and run once** to commission a new invocation. Nothing retries automatically.

No live recovery, genuine specialist invocation, target/activity/evidence mutation, Factory process operation, Git staging/commit or publication was performed. Loading the corrected application is an owner operation. Historical missing diagnostics remain unavailable; bounded projections intentionally omit arbitrary payloads, private reasoning and potentially sensitive text. Live provider behavior was not tested with genuine model turns.
