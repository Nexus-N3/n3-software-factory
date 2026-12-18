# Independent review — operational acceptance corrections OA-01–OA-12

Date: 17 December 2026. Baseline: `a6509c10301b30ae440a8cc421cae30d92a29195`.

## 1. Overall readiness

**Recommendation: changes required.** The corrections substantially improve execution observability, response handling and recovery. No new execution-security bypass or loss of the csv-inspector plan/history was established. Two remaining material issues prevent accepting the complete correction set: capacity can remain available indefinitely after expiry or an account change, and plan acceptance provides no route for a legitimate, explicit Manager disposition of a disputed material finding. These are bounded corrections; they do not justify another workflow, generic replay framework or broad refactoring.

The csv-inspector activity can reasonably resume at plan review through the proposed explicit recovery path. Its current source/Git, accepted report hashes, request approval and retained response support that conclusion. Recovery does not establish that the rejected review passed. A new approved review is a proportionate next engineering invocation. This review did not execute recovery or any genuine specialist invocation.

This assessment comes from cumulative source/policy/UI/test inspection against the baseline, inspection of new untracked implementation files, independent disposable-fixture probes, and read-only inspection of actual pending-15 evidence. The implementation report was located at the supplied repository-relative path. Its earlier final-corrections review was treated as historical material, not as this review's conclusion.

## 2. Individual acceptance assessments

Paths below are relative to the repository. Line references refer to the reviewed working tree.

| Item | Assessment | Evidence and limits |
| --- | --- | --- |
| OA-01 | Substantially implemented | `web.py:682,751` captures approved startup settings before dispatch. `activity.html` renders preparation and refreshes before a persisted execution exists. `workflow.py:978` projects starting/running/terminal states; `execution.py:219` starts in preparation and claims running after process creation. Cancellation requests remain distinct from established cleanup. Fake-provider and UI regressions cover these paths. Actual browser/native timing remains an acceptance obligation. |
| OA-02 | Implemented at code/test level | `ui/templates/macros.html:14` prioritizes specialist, requested settings, lifecycle, start and elapsed time. Completion fields are conditional; raw evidence remains accessible. Execution events now carry useful activity. No missing actual setting is replaced by a requested setting. |
| OA-03 | Implemented with a nonblocking usability defect | `execution.py:24,37,206` projects bounded commands/output, exit status, item ID and durations when a start was observed. Latest 200 events are retained; latest 40 are displayed chronologically. Server rendering escapes text and polling uses `textContent`. History retains execution metadata. **IR-OA-003:** polling closes expanded output on every successful refresh. Genuine native command-stream/browser acceptance remains outstanding; older discarded command text cannot be recovered. |
| OA-04 | Implemented truthfully | `macros.html:18–33` separates requested from explicitly reported metadata and explains unavailable actual settings. Pending-15 really has null reported model/reasoning. No new configured-thread lookup is misrepresented as independently verified per-turn telemetry. Actual settings cannot be claimed where the provider supplies none. |
| OA-05 | Appropriate targeted policy correction | `policies/testing.md:9`, `agents/planner.md:11`, and `backends.py:280` require ordinary portable commands and project-native temporary files, assigning Factory environment setup to the execution boundary. `configuration.py:195–212` already separates tool scratch/HOME from provider authentication. No target framework was added. Real specialist adherence and ordinary human reproduction still require acceptance. |
| OA-06 | Implemented for ordinary invocation approval | `workflow.py:362` expands current direction/document extracts into approved request inputs; `preview.html:62` renders current direction outside technical JSON, excluding future work. The maintained test exercises visible direction and changed validation commands. Plan bypass includes direction text but uses stored document metadata rather than the expanded document-context path, so attached extracts are not equally visible there; inspect originals when using that path. |
| OA-07 | Incomplete — material defect IR-OA-001 | The native diagnostic interface and no-turn design are sound, percentages and Unix-second resets are interpreted correctly, and refresh failures clear windows. Stored snapshots have no freshness/session invalidation. The capacity module is proportionate but cannot yet meet the requirement that stale data not appear as current capacity. See also optional resilience item IR-OA-004. |
| OA-08 | Substantially implemented | `policies/review.md:9`, `agents/plan-reviewer.md:9`, and `backends.py:280,378` give current authorized direction precedence and remove exact validation-array equality as a readiness condition. A ready review can explain ordinary refinements and supply the commands it assessed. `_check_result` still rejects readiness with unresolved mandatory findings. Ordinary corrections retain existing accepted-scope/binding and authority checks. Genuine reviewer judgment is unverified. IR-OA-002 limits the Manager's disposition authority. |
| OA-09 | Partly implemented — material defect IR-OA-002 | `workflow.py:1179–1224` supplies a digest-bound preview, rationale, skipped assurance record and separate implementation stage. UI one-use tickets/typed approval and interactive CLI implement explicit authorization. `plan_accepted` is reused for implementation, corrections, validation and Git eligibility. Bypass grants no Git operation or model turn. However, every open blocker/regression prevents bypass regardless of explicit reject/defer disposition or whether the underlying issue is a Manager-owned decision. |
| OA-10 | Implemented and independently supported | `workflow.py:1251–1293` validates all references before application and permits historical resolved IDs without changing their evidence. `_complete:1323` skips historical resolution mutation. Actual pending-15 fixture passes the maintained regression; mixed unknown/closed/unauthorized results fail before accepted reports/state application. Original PR-001 decision/resolution remains intact. Native source actions cannot be undone by response rejection; changed/unknown source correctly retains incident handling. |
| OA-11 | Implemented with justified conservative boundaries | `workflow.py:892–933` distinguishes invalid/contract response failures from transport and repository incidents. `response_recovery_preview:1115` verifies approval/digest, stopped execution/cleanup, stage/activity, recorded unchanged source/Git, a fresh matching repository observation and accepted report hashes. Manager recovery binds evidence/process adoption and retains stage/findings/reports. Drift, unknown termination and changed write invocations remain ineligible. A changed already accepted process does not silently rebind. Maintained and independent probes support these boundaries. |
| OA-12 | Implemented | `web.py:476–510` exposes bounded private diagnostics and an explicit, escaped, preformatted rejected-response group. Rejected data is outside accepted artifacts and `_inputs`; `_question_context:422` accepts requirements/report paths, not transport diagnostics. The independent post-recovery prompt probe found neither rejected content nor its transport filename. History keeps controller, transport and integrity evidence separate. |

## 3. Remaining findings

Medium findings are required corrections to claim completion of this acceptance scope. Low findings are nonblocking improvements. None requires weakening invocation security or silently resolving a finding.

### IR-OA-001 — Medium — capacity freshness and authenticated-session association end at refresh

**Sources:** `src/engineering_harness/capacity.py:38–47,65–76`; `ui/templates/base.html:1`; `ui/templates/settings.html:4–7`.

`status()` returns the saved projection unchanged. It never examines elapsed age, a passed reset, executable/authentication-session changes, or even the snapshot's structure. The UI continues to display its percentages under account capacity whenever its stored status is available. The visible timestamp and advisory snapshot wording are useful, but do not invalidate stale availability. No account/session binding survives refresh: before/after workspace-account checks protect the transaction, not subsequent display after an account switch.

**Independent reproduction:** a disposable snapshot dated `2000-01-01`, with reset Unix second `1`, still returns `status='available'` and `93%` remaining. This remains true indefinitely without a failed/manual refresh. Existing tests only check clearing after refresh failure, not ageing or session change.

**Impact:** the Manager may commission work based on obsolete or another account's capacity. Capacity is advisory and does not confer execution authority, so this is not an execution-security bypass.

**Correction:** give persisted snapshots an explicit freshness policy and historical/stale presentation; stop presenting expired windows as available current capacity. Bind reuse to a non-secret native account/session identity or clearly require fresh identity verification before describing the snapshot as belonging to the current session. Invalidate conservatively on relevant identity changes. Keep GET requests free of implicit provider activity; a manual refresh is sufficient. Add age/reset/session-transition regressions. Do not copy credentials or introduce token estimates/background monitoring.

### IR-OA-002 — Medium — disputed plan findings have no proportionate Manager disposition path

**Sources:** `workflow.py:99–100,475–479,1187–1188,1424–1450`; `policies/approval.md:7`; `docs/requirements-v0.6.md:183–187`; `docs/implementation-plan.md:303`.

`unresolved()` selects open blocker/regression findings without considering their Manager decision. `decide(reject|defer)` records the decision but deliberately leaves status open; plan bypass then refuses every such finding. Its message says to review findings individually, but doing so cannot satisfy eligibility. The implementation report explicitly confirms that rejected/deferred material findings always prevent bypass.

**Independent reproduction:** after a planned disposable activity receives PR-002, explicitly reject it with a rationale; the decision persists and bypass still raises “Outstanding material plan findings.” Deferral behaves identically. The maintained bypass test only makes the finding eligible by directly marking it resolved in fixture state; it does not demonstrate a Manager disposition route.

**Impact:** reviewers can impose another planning/review cycle for a disputed design/process obligation even when the Manager has authority to choose the outcome or accept the associated tradeoff. This conflicts with the requested human-led responsibility split and the existing explicit-disposition requirement. It does not imply that a real unresolved correctness/security blocker should be ignored.

**Correction:** distinguish an unresolved demonstrated engineering blocker from a reasoned Manager decision changing an authorized requirement or accepting a legitimate risk/tradeoff. Provide a narrow, explicit, evidence-bound disposition using existing finding/plan decisions. Keep the finding, reviewer evidence and decision history visible, and do not call it independently resolved. Bind any necessary scope/process/risk changes and retain fresh implementation/Git approval. A blanket rule ignoring all rejected/deferred findings would also be incorrect; generic deferral without a decision addressing the blocking impact should still block. Tests should cover both legitimate authority and attempted bypass of genuine engineering/security constraints.

This finding does **not** recommend bypassing live PR-002 now. Its approved correction is already reflected in pending-13's plan, and a fresh review after recovery can verify it without replanning.

### IR-OA-003 — Low, nonblocking — running output expansion is lost every poll

**Source:** `ui/static/factory.js:180–196,206`.

Each successful poll creates fresh `details` elements and replaces all event nodes, even when the events are unchanged. Any output the Manager expands closes on the next roughly 1.5-second poll. A Node VM probe of the actual maintained script opened a returned output element, polled identical events again, and observed replacement with a closed element.

**Impact/correction:** reading longer output while execution runs is unnecessarily difficult. Preserve expansion state by stable event identity or update unchanged nodes. Keep bounded text and `textContent` escaping. This need not block separately approved operational testing; completed output remains inspectable.

### IR-OA-004 — Low, nonblocking — advisory cache errors can disable ordinary pages and refresh

**Sources:** `capacity.py:44–54`; `web.py:283–287,607–612`.

Capacity cache reading is outside refresh's exception handler and is performed for every rendered page. A malformed cache causes ordinary dashboard rendering to raise `HarnessError`; the refresh action also fails before its recovery handler. The independent disposable-cache probe reproduced the dashboard failure. Atomic trusted writes reduce the likelihood; no spontaneous corruption or live outage was observed.

**Correction:** treat an invalid/unreadable optional cache as unavailable, allow explicit refresh to replace it, and keep diagnostic failure independent of ordinary workflow/evidence access. Validate the small persisted projection rather than adding a generic migration layer. This is resilience hardening, not a reason to block csv-inspector recovery.

## 4. Architecture and proportionality

The cumulative tracked diff is 361 insertions and 82 deletions in 24 files, plus the new 83-line capacity module, 326-line operational regression module, genuine-response fixture and reports. `workflow.py` grows from 1,841 to 1,983 lines; `web.py` from 802 to 832. Their size merits care, but the added paths reuse existing snapshots, evidence, decisions, tickets, templates and locks. No concrete benefit was established for splitting either module in this correction activity. The small shared `plan_accepted` predicate avoids duplicating the reviewed/bypassed distinction. Existing legacy binding/validation support has persisted activities as a real consumer; removing it merely for tidiness is unjustified.

No new dependency, workflow engine, scheduler, specialist role, target validation framework or credential mechanism was added. Capacity appropriately reuses diagnostic RPC rather than specialist execution. Its POST takes the existing nonblocking controller guard: it cannot refresh concurrently with an engineering invocation, stops no process and changes no activity state. GET rendering makes no native diagnostic call. Manual refresh and advisory account windows are proportionate; the missing freshness handling needs only a small correction.

The major policy/controller inconsistency is IR-OA-002. Policies now correctly assign ordinary refinements to the Factory and current direction to the Manager, while controller disposition eligibility remains categorical. Fix that boundary, rather than weakening result validation. Historic v0.6 documents describe the original mandatory review/default disabled backend; current authorized OA scope and current instructions govern these corrections. Historical documents should remain historical evidence.

New regressions reuse the maintained disposable fixture, scripted backend and trusted fake native executable. They meaningfully cover historical resolution, atomic rejection, provenance/integrity recovery, unchanged versus changed write failures, assurance, visible direction and event projection. Some assertions inspect rendered strings and fake execution, appropriately for these boundaries; they cannot establish browser ergonomics or specialist engineering judgment. The missed ageing, disposition and expansion cases demonstrate why 302 passing tests alone cannot establish completion. No evidence supports a larger test framework or speculative refactor. Existing engineering/hygiene/documentation/operational workflows must remain covered by the complete suite.

Command redaction is bounded heuristic defense: 4,096 command characters, 8,192 output characters per event, latest 200 events, with sensitive-marker withholding and no raw reasoning/message content. It cannot prove arbitrary output secret-free. Local session/CSRF/origin controls, CSP, private evidence handling and intentional inspection remain necessary. Rejected-response display is bounded to 200,000 bytes; raw diagnostic downloads keep their separate bound. Retained history does not promise a full unbounded command transcript. No demonstrated escaping regression was found.

## 5. Independent validation

All tests used disposable targets and scripted/trusted fake providers. No genuine specialist turn was commissioned. Maintained source/tests/policies and live records were not edited.

Commands ran from `engineering-harness` unless stated otherwise:

```bash
git status --short
git diff --stat a6509c1
git diff a6509c1 -- <reviewed source, policy, UI and test paths>
git diff --check
codex --version
codex app-server generate-json-schema --out /tmp/oa-independent-protocol
```

Diff whitespace check passed. Installed CLI reported `0.177.4`. Schema generation succeeded with a read-only PATH-alias warning; it starts no model turn. The freshly generated `v2/GetAccountRateLimitsResponse.json` supports `accountId`, nullable ordinary-usage permission, primary/secondary windows, integer `usedPercent`, Unix-second reset and multiple limit buckets. The RPC caller's allowlist (`compatibility.py:172–176`) prevents thread/turn creation before spawning the provider. Authentication comes from the existing provider environment, not copied secrets. Before/after account checks and supplied usage account IDs are checked on refresh. Independent identity mismatch/change tests confirmed unavailable output with previous percentages cleared.

```bash
NODE_BINARY=/snap/node/current/bin/node PYTHONDONTWRITEBYTECODE=1 \
  .venv/bin/python -m pytest -q -p no:cacheprovider \
  --basetemp=/tmp/oa-independent-probes-final /tmp/oa_independent_probes.py
```

**11 passed in 4.78 seconds.** This temporary probe module imports the existing `setup`, `native`, `review_state`, `reject_response` and `call_ui` fixtures/helpers. It is independent review material under `/tmp`, not an added maintained test file. Cases establish:

- Expired saved capacity remains available: a defect-confirmation assertion, not a claim that expiry is handled.
- Malformed optional capacity cache raises during normal dashboard rendering.
- Both explicit reject and defer still block plan bypass.
- Thread/start, turn/start and login RPC requests are rejected before process launch.
- Both an account switch during refresh and a mismatched usage account clear old percentages.
- Modified accepted-plan contents and modified approved-request digests each prevent recovery.
- After authorized recovery in a disposable fixture, rejected content is absent from the next specialist prompt.
- Actual polling code replaces an opened command-output element with a closed element on identical events.

The first 10-case run also passed in 5.20 seconds; the final run added the actual-script expansion probe. No product test was changed to obtain these results.

```bash
NODE_BINARY=/snap/node/current/bin/node PYTHONDONTWRITEBYTECODE=1 \
  .venv/bin/python -m pytest -q -p no:cacheprovider \
  --basetemp=/tmp/oa-independent-suite
```

The restricted full-suite attempt stopped producing output after 18 tests and was interrupted, exit 130. This is not a successful full-suite result. A host rerun was requested through the execution approval mechanism because of the documented sandbox/local-HTTP limitation:

```bash
NODE_BINARY=/snap/node/current/bin/node PYTHONDONTWRITEBYTECODE=1 \
  .venv/bin/python -m pytest -q -p no:cacheprovider \
  --basetemp=/tmp/oa-independent-host-suite
```

**302 passed, 1 warning in 253.78 seconds (4:13), exit 0.** No tests were skipped. The warning is the Starlette TestClient/httpx deprecation. This independently reproduces the reported suite count, including existing authority, execution, HTTP, approval, documentation and hygiene regressions. It does not erase the demonstrated gaps above.

Read-only standard-library checks independently compared the real response bytes with the fixture, recomputed its SHA-256, validated original request digest/approval, compared current target source/Git with the retained before/after observation, checked accepted report hashes and compared the retained plan with the original pending-15 supplied plan. All comparisons passed. These checks used repository reads with the existing `GIT_OPTIONAL_LOCKS=0` implementation; no target mutation or recovery method was invoked.

**Evidence categories:** maintained suite results and additional probes establish controller/UI/fake-transport behavior. Schema generation establishes installed protocol support without inference. The retained `/tmp/oa-native-capacity-diagnostic/codex-capacity.json` agrees with the implementation report's historical 13:54:34 UTC snapshot (58%/52% remaining); this review inspected that artifact but did not independently repeat its authenticated network retrieval. Neither that account diagnostic nor fake native execution establishes authenticated specialist competence or current capacity.

## 6. csv-inspector recovery assessment

Actual records are under `/home/mike/.local/share/n3-engineering-harness/projects/factory-acceptance/activities/csv-inspector/`. At inspection, state is blocked plan review, active run pending-15, reconciliation required under the old code, with `plan_reviewed=false`.

The retained response is **5,963 bytes**, SHA-256 **`3e3292a1e765d313ddb33763399a46418374359c4dc6bb0b5292bb1d4fd9f219`**, and byte-identical to `tests/fixtures/oa10-pending-15-response.json`. It says ready, reports no new findings, confirms historical PR-001 and resolves PR-002. Its narrative explicitly says maintained commands were not run because implementation files do not exist; prerequisite probes are not implementation tests.

`outcome.json` records specialist-contract violation; `execution.json` records transport completed, exit 0, cleanup complete and unavailable actual settings. `changes.json` has no invocation/cumulative changes and unchanged Git. The original request digest and matching approve-run decision validate. The stored supervisor identity does not identify a live matching supervisor; current source/Git equals the retained observation. Every accepted artifact hash validates. The accepted plan remains `reports/pending-13/implementation-plan.md`, hash `61141d4d715a7e51e9bcba3b27c196056adae7549d05e7f74eaa341811c56585`, matching pending-15's supplied plan. PR-001 retains its original Manager reason and pending-10 resolution; PR-002 remains open with approved correction.

The proposed procedure is reasonable: Manager-controlled application reload; installed compatibility reassessment/acceptance; explicit unchanged-stage recovery preview; rationale and typed approval adopting the displayed corrected process; then separately approved plan review. The current process differs, but the plan has not already been accepted, fitting the recovery path's explicit process adoption. Recovery retains the plan, findings and all failure evidence and returns to awaiting plan review. It does not mark PR-002 resolved or execute implementation. Git preparation, target write compatibility and implementation approval remain later separate actions.

Recheck termination, repository identity/source/Git, report hashes and preview digest at the actual decision time. If they differ, investigate using incident reconciliation; do not force this path. No new planning cycle is justified solely by the pending-15 contract rejection. A native reviewer can verify PR-002 against the existing plan. **Do not use bypass to erase it.**

Not implementing historical replay is proportionate. The old response was commissioned under an older process bundle; byte retention alone is not current authorization. A safe replay would need a separate explicit application contract and current authority validation. One new authorized review of the preserved plan is a reasonable recovery cost here. Replay absence is a disclosed limitation, not a defect or reason to rebuild the controller.

## 7. Remaining live operational acceptance

The following remain separate Manager-authorized work after any chosen corrections and application reload:

1. Reassess/accept the changed installed native contract and, before writing, the target-specific write profile. Preserve existing effective authority, protected paths, tool/network restrictions and no-automatic-progression gates.
2. Walk ordinary browser startup, polling, running details, command output, terminal history, explicit cancellation/cleanup and rejected-response inspection. Verify actual installed native event shapes and practical readability. Fixture tests are not visual acceptance.
3. Refresh account usage against the current authenticated session, verify window/reset presentation, stale/unavailable behavior and account transitions. Do not infer model readiness or independently verified actual settings from account diagnostics/configuration.
4. Perform explicitly approved csv-inspector same-stage recovery and fresh plan review, then separate Git preparation and implementation commissioning. Verify PR-001 history remains unchanged and PR-002 receives evidence-based disposition.
5. Establish genuine specialist engineering judgment: honor current Manager direction, leave scratch configuration in the Factory, use portable maintained validation, implement ordinary refinements without procedural loops, distinguish material blockers from guidance, and reproduce delivered software through ordinary human commands.
6. Complete applicable authenticated engineering, hygiene, documentation and context-only operational acceptance, including actual native tool isolation, meaningful independent review and delivery evidence. Guidance remains human-executed external work. Passing trusted fake-provider tests cannot substitute for these outcomes.

## 8. Final recommendation and preservation

**Changes required for full OA-01–OA-12 correction acceptance:** address IR-OA-001 and IR-OA-002 with focused regressions. IR-OA-003 and IR-OA-004 are nonblocking improvements. No broad restructuring or historical-response replay is recommended. The recovery mechanism itself is sufficiently supported to present for a fresh Manager decision; this review grants no recovery or execution authorization.

Only this independent report was added to the repository by the review. Final `git diff --stat a6509c1` matches the initial tracked diff (24 files, 361 insertions, 82 deletions); final status adds only this report to the initial untracked list. Existing uncommitted implementation, tests, policies and reports were left in place. No live Factory record or historical evidence was edited; no target repository change, application stop/restart, genuine specialist invocation, recovery execution, staging, commit, push, merge, publication or deployment was performed.
