# Factory Test workflow activation

16 December 2026

## Delivery status

The application changes admit the complete existing `factory-test / engineering / native-validation` engineering workflow. Fixed-attempt and planning-only dispatch restrictions have been removed. Every invocation still requires its own exact-input owner approval; execution stops at the next owner decision. No genuine specialist invocation was initiated during development.

**Operational acceptance is incomplete.** Target-specific native write verification could not execute inside this development session's restricted sandbox. Genuine writes remain gated. The revised native configuration also requires fresh compatibility verification and explicit owner acceptance. The owner's running UI has not been stopped, restarted, terminated or replaced; the owner must restart/reload its application process before using these changes; a browser refresh alone does not load the Python changes.

The owner's accepted genuine planning result (49.285 seconds, exit 0) remains accepted evidence. This work does not repeat or supersede that invocation.

## Implementation

`workflow.py` now admits the six existing engineering stage/role/authority contracts only for the existing activity and canonical registered Factory Test repository:

| Stage | Specialist | Repository authority |
| --- | --- | --- |
| planning | planner | read-only |
| plan-review | plan-reviewer | read-only |
| implementation | implementer | repository-directory write with separately approved engineering file scope |
| independent-review | independent-reviewer | read-only |
| correction | corrector | repository-directory write limited by selected findings and approved scope |
| acceptance | acceptance-reviewer | read-only |

The dispatch guard runs before preparation and transport. Existing workflow definitions, plan binding, findings decisions, feedback, correction selection, transition validation, approval tickets and owner closure are reused. Other repositories, activities, documentation and operational guidance remain outside genuine execution authority. No stage launches its successor and no failed invocation retries itself. Failed runs still require explicit recovery decisions.

Write preparation and execution now require current accepted compatibility evidence containing a passed `factory-test-write-profile` check for the current target boundary layout. `compatibility.py` adds that check to the existing Settings/CLI compatibility verification when Factory Test is registered. It builds a disposable replica of boundary path types, using synthetic contents only. Positive source/scratch writes must succeed; existing Git/environment writes and sensitive/private reads must fail. Changed target boundary layouts invalidate write readiness. Existing synthetic patch and filesystem-helper compatibility checks remain required as part of the assessment.

`configuration.py` expresses sensitive leaf denies as literal-matching native deny globs, such as `[.]env`, avoiding exact absent-leaf mask targets. It retains the repository-directory write grant, Git/environment read grants, command-network restriction and existing tool/environment controls. No alternative isolation mechanism, monitoring service or live-provider switch was introduced. Runtime acceptance of the revised pattern handling remains outstanding; strict parsing alone does not establish enforcement.

Provider, approval and Settings wording, the footer, README and onboarding now describe the complete restricted workflow. Root process definitions, policies and specialist instructions were not changed, so this update does not itself require replanning the accepted activity.

## Progress monitoring findings and correction

The actual polling route is `GET /projects/{project}/{kind}/{activity}/progress`. It calls the read-only raw state projection and `Harness.progress()` without acquiring the controller lock. The execution worker holds the controller lock through its invocation; cancellation uses a separate path and does not acquire it.

The response Content Security Policy omitted `connect-src` while specifying `default-src 'none'`. This blocks the browser's same-origin `fetch`, explaining the demonstrated retry message despite retained backend events. The response now includes `connect-src 'self'`. No cross-origin connection permission was added.

The browser now updates the displayed elapsed clock independently of polling, retains the last event display during temporary failures, bounds a fetch to ten seconds, and retries serially at the existing interval. Invalid JSON/status responses recover through the same retry path. Successful polls display bounded execution events and reported metadata. Terminal polling navigates to the canonical activity URL, dropping an older report selection so the latest result appears. Navigation ends polling; it never starts another specialist. Existing cancellation and process cleanup/recovery controls remain intact.

The temporary “Another harness command is active” preview message originates from the nonblocking exclusive controller lock. Preview legitimately needs that lock to bind exact inputs and cannot overlap a mutating action or active invocation. Code inspection and tests establish that progress polling does not take this lock. The historical competing action cannot be identified from the available evidence; there is no evidence that polling acquired it. The exclusive approval/mutation lock was retained.

## Target write readiness and compatibility

The actual target has `.git` as a directory; `.venv`, `venv`, `node_modules`, `.env`, `.ssh`, `.aws`, `credentials` and `secrets` are absent. It therefore has the absent-deny-target layout relevant to the earlier limitation.

Actual no-inference checks used installed Codex **0.177.4** and disposable data:

| Check | Result |
| --- | --- |
| Strict configuration parsing with revised literal-matching deny patterns | Exit 0; no stderr |
| Target-shaped native write boundary probe, with temporary native home outside `/tmp` | Exit 1 before command execution |
| Native prompt/profile construction with revised patterns | Exit 1 before prompt construction |

The native failures report: `error building bubblewrap command: app-server socket directory must be a user-owned directory with mode 0700`. This session exposes `/tmp/codex-daemon-1001` with mode `000`. No host permissions or existing daemon directory were altered. An earlier disposable probe under `/tmp` additionally reported the documented native helper-home restriction; placing that temporary home in the source workspace removed that warning but did not remove the daemon-directory blocker. These are startup failures, **not successful denial tests**. Native write acceptance has not been manufactured from them.

The current compatibility fingerprint is `ef5e9663b6d95d8d3aa11e9b9acaa8427bd550fafb81e2acf31ccf8332b29be9`. Metadata-only inspection reports `verification-required`. The compatibility index and previous accepted assessments were not changed or accepted on the owner's behalf. The builder/assessor changes intentionally invalidate the prior fingerprint. Use the existing compatibility verification and explicit acceptance controls after the owner reloads the application, outside this restricted development runner. A failed check must remain blocking.

The actual activity also retains protected pre-existing work in **`demo.py`**, outside its proposed `numeric_stats.py`, `test_numeric_stats.py`, `README.md` scope. The existing native write control refuses any pre-existing protected owner changes. That control was retained, so successful native profile acceptance alone will not make implementation available in this activity's present protected state. Resolving that repository prerequisite requires an owner decision outside this development task. This report does not authorise discarding, restoring or modifying that work or rewriting the activity's protection records.

## Verification

All specialist execution tests used trusted fake executables and disposable repositories. They establish controller/transport behaviour, not native sandbox enforcement or genuine specialist competence.

The complete maintained command was attempted with a 150-second limit:

```bash
NODE_BINARY=/snap/node/current/bin/node timeout 150 .venv/bin/python -B -m pytest -q \
  -p no:cacheprovider --basetemp=/tmp/factory-activation-full --tb=short
```

It stalled at the existing in-process HTTP client test and ended with exit 124 after 18 completed tests. A separate minimal FastAPI/httpx ASGI request also stalled and timed out after ten seconds. These results do not establish HTTP/browser acceptance. No test client, dependency, server, or security setting was replaced to avoid the limitation.

The supported regression selection excludes the ten existing `tests/test_ui.py` HTTP tests and the activation HTTP test. Those tests remain maintained and should be run in the owner's ordinary terminal. Endpoint/template, worker, middleware-response and JavaScript checks remain included:

```bash
NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -B -m pytest -q \
  -p no:cacheprovider --ignore=tests/test_ui.py \
  -k 'not test_activation_http_approval_boundary_fake_only' \
  --basetemp=/tmp/factory-activation-confirmed --tb=short
```

**Final supported selection: 198 passed, 1 skipped, 1 deselected in 109.90 seconds; exit 0.** The skip is the existing offline Bubblewrap boundary test: `Failed to create NETLINK_ROUTE socket: Operation not permitted`. The deselected test is the activation HTTP test; ten other HTTP tests are excluded by the explicit module selection above. This is a passing supported regression run, not full boundary/HTTP acceptance.

Coverage includes all six production-dispatched specialist contracts with independent per-stage approvals; read/write configuration selection; valid transitions; selected corrections and reviewer-only finding resolution; owner closure; wrong activity/repository/role/authority rejection; stale and missing approvals; changed policy/compatibility/repository rejection; target-layout acceptance binding; retained reports/history; failed-response diagnostics and explicit recovery without an attempt limit; polling events during a live fake invocation under the controller lock; cancellation with confirmed cleanup; response CSP; independent elapsed-clock ticks during failures; retained events, retry recovery and terminal navigation to the latest activity result.

Intermediate verification found old tests asserting the superseded planning-only/attempt-count restrictions. Those assertions were updated to the owner's new workflow authority while retaining failure, reconciliation, approval and evidence-preservation assertions. A newly added fixture initially tried to let the corrector resolve its own finding; the existing response validator rejected that correctly. The fixture now leaves resolution to the acceptance reviewer. The targeted updated recovery tests passed: **2 passed, 14 deselected in 4.92 seconds**.

## Preservation and evidence

Before/after SHA-256 inventories matched for **all 34 target repository files**, including Git metadata, and **all 86 private workspace files**. No files were added or removed in those locations. The original failed planning invocation, owner reconciliation, successful planning reports, sealed requirements, state and compatibility index remain unchanged. The activity remains `plan-review / awaiting`, with the same two recorded attempts and protected `demo.py` work.

Local development evidence is retained at:

- `/tmp/factory-activation-preservation-before.json` and `/tmp/factory-activation-preservation-after.json`.
- `/tmp/factory-activation-native-evidence/` — strict configuration, target write startup failure and prompt construction failure.
- `/tmp/factory-activation-full.log`, `/tmp/factory-activation-final.log`, `/tmp/factory-activation-confirmed.log`, and `/tmp/factory-activation-recovery.log` — actual test results, including intermediate failures and the bounded full-suite timeout.

Only this application's source, maintained tests and documentation were edited. Temporary synthetic native homes created in the source workspace were removed after copying their result summaries to `/tmp`. No dependency installation, authentication, genuine model turn, operational guide execution, registered-target edit, activity-record edit, source/target Git mutation, commit, push, PR, merge or deployment occurred. Maintained tests constructed only disposable fixture repositories. Existing UI/application processes were untouched. Timeout/interruption controls were applied only to isolated development test processes.

## Proceeding to independent plan review

1. **Owner action:** reload the existing UI application process when appropriate to load this code. This report does not perform or authorise an automatic restart. Keep its existing workspace, process root and loopback configuration.
2. In an ordinary owner terminal, run the complete maintained `python -m pytest` procedure, including HTTP tests and the local boundary check that this restricted runner could not establish. Do not treat skipped boundary checks as acceptance.
3. In **Settings**, choose **Verify installed Codex compatibility**. Inspect the new assessment, including `factory-test-write-profile`. These diagnostics use disposable data and do not launch a specialist. Accept only a successful current assessment with an explicit reason and `ACCEPT`. If native startup/profile checks still fail, retain that evidence and leave genuine execution blocked.
4. Return to the existing `factory-test / engineering / native-validation` activity. Do not create a replacement activity, replan, reconcile or rewrite protection records merely to load the activation changes. The accepted planning inputs are already present.
5. Select **Restricted Codex**, then **Preview next action**. Confirm `plan-review / plan-reviewer / read-only`, the retained assessment and implementation plan, sealed requirements, exact repository and expected `plan-review.md` output. Review model/reasoning, limits, policy evidence and exact inputs. Enter `APPROVE` and choose **Approve and run once** only when satisfied.
6. During that separately owner-approved invocation, confirm elapsed time and events update, transient failures recover, cancellation remains reachable, and completion displays the latest result. This actual-browser/genuine-execution observation remains outstanding; no genuine invocation was used to test the change.
7. Review the independent plan review and disposition any findings through existing controls. A ready review only proposes implementation. Before any implementation/correction, the owner must resolve the existing protected-work prerequisite without discarding owner work, establish current native write-profile acceptance, and separately approve the actual invocation and proposed file scope. Acceptance review still leads to a separate owner closure decision.

No further stage-specific activation code is intended. **This delivery does not claim the requested complete workflow is operationally ready:** native write-profile acceptance, full HTTP/browser verification, owner reload and the protected-work prerequisite remain open. None has been bypassed.
