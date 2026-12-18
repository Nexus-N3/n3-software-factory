# Operational acceptance corrections — implementation report

Date: 17 December 2026. Repository: `engineering-harness`.

## Baseline and authority

The inspected baseline was `a6509c1` (`Establish N3 Software Factory baseline following US12 and hygiene corrections`). The working tree initially contained one untracked owner document, `docs/reviews_and_reports/2026-12-17-factory-final-corrections-independent-review.md`; it was left untouched. No commit, staging, push, publication, deployment, application stop or application restart was performed.

The genuine `factory-acceptance/engineering/csv-inspector` records were read for diagnosis. Its six recorded invocations are pending-1, pending-3, pending-7, pending-10, pending-13 and pending-15. It remains at blocked plan review, with PR-001 resolved in pending-10 and PR-002 open with approved correction. Neither its workspace records nor `/home/mike/Desktop/apps/dev/factory-acceptance` were modified. No genuine specialist invocation or live recovery was performed.

The pending-15 retained response is 5,963 bytes, SHA-256 `3e3292a1e765d313ddb33763399a46418374359c4dc6bb0b5292bb1d4fd9f219`. Its unchanged bytes were copied into a regression fixture. Its outcome record says `specialist-contract-violation`, while execution says `transport-completed`, exit 0 and cleanup complete. `changes.json` records no invocation or cumulative changes and unchanged Git. The diagnostic reason is `Resolution refers to unknown or closed finding`.

## Findings, causes and corrections

“Implemented” below means code and regression coverage exist. It does not imply that the Manager's running application has loaded these changes or that new genuine specialist executions have been accepted.

| Finding | Root cause and inspected evidence | Correction and status |
| --- | --- | --- |
| OA-01 | The web worker became busy before `_next` persisted its run. The activity could refresh without an execution panel, and the previous busy message implied execution before native startup. | **Implemented.** Immediately show invocation preparation from the approved worker request, including requested overrides. Persisted progress distinguishes `starting` from running; native running is established after process creation. Completed, failed, interrupted and cancelled states remain distinct. Cancellation requests do not establish termination. |
| OA-02 | `execution_metrics` displayed actual settings, finish time, usage, outcomes and repository verification unconditionally, producing pending/unknown fields during execution. | **Implemented.** Active execution prioritizes specialist, requested settings, state, start/elapsed time, live activity and cancellation. Completion fields appear in terminal details. Sparse actual settings are omitted with an explanatory limitation. Complete raw metadata, usage and diagnostic null values remain in history/evidence. |
| OA-03 | `execution.py` explicitly discarded commands and payload text from every event, retaining only event/item type and elapsed time. The UI showed ten generic events in a preformatted numbered sequence. The genuine execution therefore cannot supply historical command details. | **Implemented; new genuine command-stream rendering remains unverified.** Project bounded command text, output, ID, status and exit code from command-execution events. Derive duration only when the matching start was observed. Retain the latest 200 events; display the latest 40 as separate chronological list entries with expandable output. Escape output in server templates and use DOM `textContent` in polling. Preserve events after completion through existing execution evidence. Never expose reasoning or raw agent-message text. |
| OA-04 | pending-15 contains null `reported_model` and `reported_reasoning`. The installed 0.177.4 schema describes configured thread model/effort as configuration, explicitly not per-turn telemetry. Requested values cannot establish actual execution. | **Implemented representation; independently verified actual values unavailable for the inspected execution.** Keep requested settings separate from explicitly reported native metadata. Explain the missing telemetry once instead of presenting repeated unknown fields. Do not query configured settings and relabel them as verified actual values. No additional model turn was commissioned to investigate this. |
| OA-05 | pending-1 planning persisted its invocation scratch directory. pending-7 replaced this with custom TMPDIR validation, `tempfile.tempdir` assignment and scratch-configuration tests. Runtime `native_configuration` already supplies scratch through TMPDIR, HOME and its shell environment. Prompt instructions said to use scratch but did not explicitly require maintained-command portability or separate Factory environment responsibility. | **Implemented policy/prompt correction; future specialist adherence requires genuine acceptance.** State portability, ordinary human execution, native temporary-file facilities and execution-environment ownership explicitly in testing policy, planner instructions and the native response contract. Prohibit persistent invocation paths, Factory-specific scratch tests and unnecessary environment infrastructure in target software. Preserve existing scratch restrictions and environment configuration. No new validation framework or target test machinery was added. |
| OA-06 | Current direction was already included in exact approval binding but ordinary approval rendering emphasized the original objective and document names. | **Implemented.** Render current Manager direction and supplied textual extracts prominently in the human-readable approval, including plan acceptance. Retain exact JSON, hashes, document originals and historical direction. Future-work entries remain outside the current invocation. |
| OA-07 | `provider_readiness` exposed account availability as unknown. There was no account-level usage projection. Installed Codex 0.177.4's generated `GetAccountRateLimitsResponse` schema supports primary/secondary windows and multiple buckets through `account/rateLimits/read`. | **Implemented and genuinely verified through a no-turn native diagnostic.** Reuse the diagnostic RPC client and fixed context-only configuration with native authentication. Read account identity before/after usage; reject mismatches. Settings offers manual refresh, reset times, last successful refresh, low-capacity warnings at 20% or less and provider restrictions. A global snapshot is available across projects/approval pages. Unsupported, invalid or unavailable data is explicit; failed refresh clears percentages while retaining last-success time. No token-based estimates, credentials, account IDs or raw auth/config errors are stored in the usage projection. |
| OA-08 | pending-10 required another planning cycle solely to remove obligations already contradicted by Manager direction, while confirming suitable architecture, scope and commands. The controller also required ready reviewers to echo the planner's validation-command array exactly. | **Implemented.** Review policy and planner/reviewer prompts give current authorized direction precedence and distinguish material blockers from implementation guidance. A ready reviewer records the portable commands it actually assessed and explains refinements; string inequality alone no longer forces replanning. Material objectives, architecture, risk, authority and scope changes still require decisions. Findings still require evidence and known material blockers still prevent ready outcomes. No extra role or workflow was introduced. |
| OA-09 | Implementation and related gates assumed independent plan review was the only route to plan eligibility. No explicit Manager bypass decision existed. | **Implemented.** Add bound plan-acceptance preview/approval with required rationale and `APPROVE`, in UI and CLI. Record `skipped-by-manager`; keep `plan_reviewed` false. A small shared eligibility predicate recognizes independent review or the explicit bound Manager decision. Preserve historical reviews and every finding. All open material plan findings prevent bypass, even when deferred/rejected; there is no automatic resolution. Scope, validation proposal, current direction and process adoption are bound. Git preparation, write compatibility and implementation invocation remain separately authorized. New and revised plans can use it when awaiting plan review. |
| OA-10 | `_check_result` required every resolved ID to be open. `_complete` would overwrite `resolution_run` even for a historical confirmation. Actual pending-15 returned ready, no findings, and both PR-001 and PR-002. | **Implemented.** Existing resolved IDs are harmless confirmations. Skip their mutation entirely, preserving decision, reason, original resolution and history. Validate all IDs and newly verified resolutions before engineering state or reports are applied. Unknown IDs, other closed statuses and unauthorized resolutions still fail. The genuine retained response is a regression case. Invalid mixed responses leave findings, artifacts, stage and target content consistent; only normal attempt/approval/failure evidence is appended. |
| OA-11 | Exception handling required reconciliation for repository-reading native roles even after cleanup and exact unchanged-state verification. Response contract rejection was treated like a repository incident. Reconciliation always invalidated the plan and returned to planning. | **Implemented with the authorized same-stage alternative.** Classify provider/transport, invalid response, specialist contract, engineering outcome and integrity incidents separately. A stopped response validation failure with verified unchanged source/Git blocks for a Manager decision without mandatory repository recovery. The explicit recovery preview also supports the legacy blocked condition: verify original request digest and approval, role/stage, cleanup, stopped supervisor, retained integrity evidence, current repository identity/content/Git and report hashes. Approve a rationale to retain the plan, findings and stage. Where appropriate the preview explicitly binds adoption of the corrected process baseline. Source drift, uncertain cleanup, unavailable verification and incompatible already-reviewed process baselines remain ineligible. Write authority alone does not force reconciliation when the invocation demonstrably made no changes; changed write invocations remain ineligible. Transport/integrity incidents retain conservative reconciliation. No automatic retry/progression. Historical-response replay is unsupported; see below. |
| OA-12 | A private diagnostic-download allowlist already retained `final-response.bin`, but the ordinary document/evidence navigation enumerated accepted reports and a top-level evidence allowlist excluding that transport file. | **Implemented.** Add an explicit “Rejected specialist responses” document group and opt-in escaped text inspection. Never parse it into accepted artifacts or specialist context. Label it rejected, untrusted and not applied. Preserve bounded private downloads and separate controller outcome/error, transport outcome, repository observations and diagnostic evidence. Existing local access/session/CSRF controls remain. |

## Policies, architecture and proportionality

Targeted changes were made to `policies/testing.md`, `policies/review.md`, `policies/approval.md`, `agents/planner.md` and `agents/plan-reviewer.md`, and the native response-contract instructions. They cover portable validation, environment ownership, current Manager direction, materiality, historical confirmations and explicit review bypass. `AGENTS.md` no longer describes the already implemented native integration as a simulated-only initial release; it preserves separate execution authority, isolation, compatibility and operational restrictions.

The existing sequential workflows, result schema vocabulary, controller, tickets, decisions, report revisions, subprocess supervisor, polling and evidence interfaces are reused. There is no new specialist role, scheduler, retry loop, monitoring service, database, dependency, authentication mechanism, target-project framework or generic replay framework. `capacity.py` is a small account projection/refresh adapter over the existing diagnostic client. The shared `plan_accepted` predicate avoids duplicating eligibility checks while preserving the meaning of independent review. Existing simulated and native paths remain available under their original authority gates.

## Files changed and purpose

All paths below are relative to the repository.

| Files | Purpose |
| --- | --- |
| `src/engineering_harness/workflow.py` | Idempotent findings, failure classification, stage recovery, explicit review bypass/eligibility, assurance and lifecycle/history metadata. |
| `src/engineering_harness/backends.py` | Portable/proportionate specialist contract, explicit assurance input, removal of mechanical command-array equality. |
| `src/engineering_harness/execution.py` | Bounded, redacted native command-event projection and observed command duration. |
| `src/engineering_harness/capacity.py` (new) | Native account-level usage projection, identity checks, manual refresh and unavailable handling. |
| `src/engineering_harness/compatibility.py` | Permit only the additional diagnostic `account/rateLimits/read` RPC; thread/turn creation remains excluded from the diagnostic client. |
| `src/engineering_harness/cli.py` | Bound recovery/bypass previews and explicit interactive decisions; truthful plan-assurance wording. |
| `src/engineering_harness/web.py` | Existing ticket/controller integration, rejected-response reader, startup metadata, capacity refresh/context and truthful workflow presentation. |
| `src/engineering_harness/ui/templates/activity.html` | Immediate preparation feedback, review bypass, stage recovery, assurance labels and separate controller outcome. |
| `src/engineering_harness/ui/templates/preview.html` | Human-readable current direction, concrete decision summaries and required rationale. |
| `src/engineering_harness/ui/templates/macros.html` | Focused active metadata and chronological expandable command log. |
| `src/engineering_harness/ui/templates/base.html`, `settings.html` | Global account snapshot and manual account usage controls/details. |
| `src/engineering_harness/ui/static/factory.js`, `factory.css` | Safe live event DOM rendering, startup polling and readable bounded log layout. |
| `AGENTS.md`, `agents/planner.md`, `agents/plan-reviewer.md`, `policies/testing.md`, `policies/review.md`, `policies/approval.md` | Targeted instruction/policy corrections described above. |
| `tests/test_operational_acceptance.py` (new), `tests/fixtures/oa10-pending-15-response.json` (new) | Actual-response regression and coordinated recovery, authority, atomicity, bypass, direction, startup, command/event and capacity cases using disposable fixtures. |
| `tests/test_execution.py`, `tests/test_response_diagnostics.py`, `tests/test_engineering_validation.py`, `tests/test_ui_refinement.py` | Update earlier expectations for corrected contracts and readable DOM, while retaining termination, integrity, HTTP and approval checks. |
| `docs/ui-onboarding.md` | Maintained Manager instructions and updated operational semantics. |
| This report | Consolidated corrective activity, evidence, validation and acceptance limitations. |

## Validation and genuine diagnostic evidence

Final validation results are recorded below after the complete regression run. All specialist execution tests use scripted/synthetic providers or trusted fake executables against disposable targets. These do not establish authenticated specialist competence or new real execution acceptance.

Development checks included:

- `NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q tests/test_operational_acceptance.py` — initial coordinated cases: 17 passed before additional UI/event coverage was added.
- `NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q tests/test_response_diagnostics.py tests/test_operational_acceptance.py` — 33 passed at the intermediate recovery/diagnostic milestone.
- Focused execution/workflow/UI runs caught old unconditional-reconciliation/equal-command expectations, a prompt-hash ordering error during development, standalone-template context assumptions and a new test's cancellation-section assumption. They were corrected rather than bypassing the checks.
- The first restricted full run stalled at local HTTP testing and was interrupted. The authorized host full run completed with 290 passed and 10 failed; nine were standalone templates missing capacity context and one was the new cancellation-section test assertion. Final results follow after correction.
- `git diff --check` — clean during development; final result below.

Installed-interface investigation used `codex --version` (0.177.4), `codex app-server --help` and `codex app-server generate-json-schema --out /tmp/oa-codex-schema`. These started no model turn. Generated protocol schemas remain disposable local diagnostic material; no generated schema dependency was added to the application.

A genuine account-capacity diagnostic invoked the implemented refresh function with its storage root `/tmp/oa-native-capacity-diagnostic`, not the live Factory workspace. The restricted attempt ended before native initialization and correctly returned unavailable. After explicit host execution approval, the same native diagnostic succeeded at **2026-12-17 13:54:34 UTC**, using Codex 0.177.4 and existing native authentication:

| Provider window | Remaining at that snapshot | Reset (UTC) |
| --- | --- | --- |
| 300 minutes | 58% | 17 December 2026 15:54:14 |
| 10,080 minutes | 52% | 23 December 2026 06:05:05 |

These are historical provider-reported percentages, not current guarantees or estimates. The native diagnostic started no specialist thread/turn and stored only projected usage metadata. Its account-read/usage/account-read identity checks succeeded. No credentials were opened/copied by Factory code or added to the report. This verifies account retrieval, not genuine specialist execution or browser acceptance.

Final validation milestones:

- `NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q tests/test_operational_acceptance.py tests/test_ui_documents.py tests/test_workflow.py tests/test_approvals.py tests/test_engineering_validation.py tests/test_ui_refinement.py` — **85 passed** in 69.98 seconds.
- `NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q tests/test_operational_acceptance.py tests/test_engineering_validation.py` — **39 passed** in 33.80 seconds after the final unchanged/changed write-role recovery cases and accurate bypass-validation provenance were added.
- An intermediate complete host run passed **300 tests**, with one existing Starlette/httpx deprecation warning. The final complete run includes the additional two write-role cases.

Final complete regression command (authorized host execution because the restricted HTTP runner stalled):

```bash
NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q
```

Result: **302 passed, 1 warning in 270.06s (0:04:30)**. Exit status 0. No skipped tests. The warning is the existing Starlette TestClient/httpx deprecation; no dependency changes were made to suppress it. Full output is retained at `/tmp/oa-full-suite-host.log`.

Final `git diff --check`: clean. The final source, including scoped-write integrity handling and bypass provenance, is covered by this complete run.

The response fixture was verified byte-for-byte identical to the retained live response after development. A final read of live activity metadata still showed blocked plan review, active run pending-15, PR-001 resolved by pending-10 and PR-002 open. Development logs are retained under `/tmp/oa-*.log`; these local logs are not committed product artifacts.

## Supported csv-inspector recovery procedure

This procedure was **not executed against the live activity**. The preserved records have the structural characteristics required for the new path, but the recovery preview must establish current integrity at the time of the decision.

1. Complete fresh independent review of this working tree. At the Manager's chosen time, restart the Factory on the corrected code. Development has not stopped or replaced the running application.
2. Open Settings. Source fingerprints for the native backend/supervisor/assessor have changed, so existing compatibility acceptance will require reassessment and explicit acceptance before another native invocation. Target write-profile acceptance remains a separate requirement before implementation. Do not weaken these checks to resume acceptance.
3. Open `factory-acceptance` → `csv-inspector`. Inspect pending-15's rejected response and separate controller/transport/integrity evidence. Use **Review recovery of current stage**, rather than repository adoption for fresh planning.
4. The preview must verify the approved original request/provenance, plan-review/read-only role, stopped supervisor and cleanup, unchanged recorded source/Git and a fresh identical current observation. It also checks retained accepted-report hashes. Inspect the displayed previous/current process baseline and the effect of adopting the corrected process. A changed already-reviewed process is not silently rebound. If any check fails, stop and investigate; ordinary repository reconciliation remains available for a genuine incident.
5. Enter a recovery rationale and type `APPROVE`. This records a recovery decision and leaves the activity **awaiting plan review** with its existing plan, findings and all pending-15 failure evidence preserved. PR-001 remains resolved under its original resolution. PR-002 remains open; recovery does not claim that pending-15 passed.
6. Separately preview and approve a plan-review invocation to verify the existing corrected plan and outstanding PR-002. Do not rerun planning solely because the old response was rejected. The corrected resolver can accept a historical PR-001 confirmation without changing its evidence. A ready reviewer can resolve PR-002 under the existing rules. The controller then stops for implementation preparation/approval.
7. Alternatively, Manager review bypass is available only when awaiting plan review and no open material plan findings remain. It cannot be used to erase or silently accept PR-002. With the current recorded open PR-002, bypass is ineligible.
8. Prepare Git separately through the controller, satisfy write compatibility and obtain a fresh implementation preview/approval. Recovery, plan acceptance and usage refresh never launch implementation.

CLI equivalent for steps 3–5, from this repository's configured environment:

```bash
harness --home /home/mike/.local/share/n3-engineering-harness activity recover-response factory-acceptance csv-inspector --preview
harness --home /home/mike/.local/share/n3-engineering-harness activity recover-response factory-acceptance csv-inspector --digest DIGEST_FROM_CURRENT_PREVIEW --reason 'Manager approves verified unchanged plan-review stage and displayed corrected process baseline'
```

The second command requires interactive `APPROVE`. Do not run these commands as a development test or edit persisted workflow state manually.

### Why the retained response is not replayed

There is no supported historical-response replay contract in the baseline. Its original approval binds the earlier process/policy bundle. This corrective activity changes that bundle and response semantics. A preserved response hash establishes retention integrity; it does not make the original authorization compatible with newly constructed current inputs. Applying old output as though it had run under the current process would conflate those approvals. No general replay/rebinding mechanism was added. The supported conservative alternative is explicit unchanged-stage recovery plus one separately approved review of the existing plan. **Historical response reprocessing remains unsupported**, and pending-15 is never silently accepted or relabeled.

## Manager verification

Use a disposable registered activity first. No additional genuine specialist turn is implicitly authorized by these instructions.

1. Refresh native account usage in Settings. Confirm the snapshot timestamp, both applicable windows/reset times and global snapshot visibility. Confirm an unavailable refresh reports a limitation rather than an estimate or old percentages.
2. Supply concise Manager direction. Preview an action and verify the ordinary summary includes it before opening technical JSON. Cancel the preview; no invocation should exist.
3. Approve one disposable/simulated invocation, observing immediate preparation feedback, exact requested overrides and no premature process-start claim. On a separately authorized native acceptance run, inspect actual command starts/completions, exit status, duration where available and expandable output. Verify the panel does not repeat unavailable completion fields, actual settings are never inferred and cancellation remains a request until cleanup evidence exists.
4. After completion, open latest execution and invocation evidence. Confirm technical metadata and command history persist. On a disposable rejected response, open its separately labeled document and diagnostics; it must not appear as an accepted report or new engineering outcome.
5. On a plan awaiting review, inspect the recommended independent path and explicit Manager bypass. Confirm a rationale and exact approval are required, bypass is recorded as skipped, findings remain visible, blockers prevent bypass and implementation does not start. Test a revised plan similarly.
6. Exercise stage recovery on a disposable stopped/unchanged read-only rejection; confirm plan, findings, stage and failed evidence are retained. Exercise source/Git drift or unknown termination fixtures and confirm unchanged-stage recovery is refused.
7. Review plan/reviewer behavior during the separately authorized next genuine acceptance execution: current direction should govern, commands should remain portable, ordinary refinements should be implementable within scope, and material deficiencies must still block. Fixture tests cannot establish these specialist engineering judgments.

## Security, compatibility and remaining limits

- Existing role filesystem/network restrictions, protected paths, Git isolation, request/prompt digests, explicit invocation approvals, supervisor termination checks and repository observations remain. No automatic retry, progression, scope expansion, Git operation or acceptance was introduced.
- Recovery is a recorded adoption of a verified unchanged stage, not repository repair, rollback or response acceptance. Unreliable observations, unexplained changes, protected/Git incidents or uncertain termination retain mandatory investigation/reconciliation. New invocation previews still enforce current compatibility, policy and authority.
- Command/output projection uses conservative sensitive-marker withholding and size limits (command 4,096 characters; output 8,192 per event). This is defense in depth, not a proof that arbitrary output is secret-free. Existing local-session/private-workspace requirements still apply. Reasoning and raw messages remain excluded from public event projections. Rejected response inspection is an explicit private action, escaped and bounded to 200,000 bytes; raw downloads retain their existing private access controls.
- Old executions cannot recover command text that their event projection discarded. Actual model/reasoning remain unavailable where the native stream does not independently supply them. Configured values and token totals are not substitutes.
- Account usage is advisory, shared and time-sensitive. Retrieval was genuinely verified without a model turn; later provider versions, policy changes, account restrictions or outages can make it unavailable. Manual refresh and explicit errors are intentional. Spending restriction flags are shown; the implementation does not reproduce the provider's full billing/credit-management UI.
- Additive state fields preserve old activity records; no bulk migration or historical-evidence rewrite occurs. Independent-review completion and Manager bypass remain distinct. Process changes invalidate existing process-bound approvals; the explicit eligible recovery/bypass paths bind process adoption, and other material changes retain existing replanning rules.
- A Manager-controlled application restart and compatibility reassessment are required before corrected operational acceptance. The Manager's running Factory was not restarted. New genuine specialist execution, visual browser walkthrough and operational csv-inspector recovery remain **unverified/not performed** in this development activity. Fresh independent review is outstanding; the working tree is left uncommitted for it.
