# N3 Software Factory — UI refinement implementation and verification

15 December 2026 · Local simulated execution only · Independent review pending

## Initial assessment and preservation

Reviewed the source, `AGENTS.md`, requirements v0.6, implementation plan v0.3 (including P6), architecture, policies and three declarative workflow definitions, README, both onboarding guides, and the original core/UI implementation reports. The owner’s 31-test local verification and browser engineering walkthrough are historical evidence, not results newly obtained in this runner.

Neither the supplied workspace nor `engineering-harness/` contains accessible Git metadata. `git status --short` returned “not a git repository”; staged/unstaged changes cannot be identified against HEAD. Before editing, a snapshot of the supplied checkout was preserved at `/tmp/n3-ui-refinement-baseline`. Changes were compared against that snapshot. The owner’s isolated Python 3.12 README setup and `Referrer-Policy: same-origin` correction were present. The isolated setup is retained; the contradictory claim that its pip provisioning commands do not fetch dependencies was corrected. Security middleware and the referrer-policy value remain unchanged. No unrelated source or private activity records were overwritten.

The existing controller already retained original finding evidence and immutable report revisions. The principal defects were duplicate decision persistence, incomplete report content, approval freshness after round-trip state changes, and presentation that obscured decisions and document relationships. The implementation therefore extends the existing controller and server-rendered views, without replacing their architecture.

## Implementation summary

- Dashboard: prominent registration button and native accessible dialog, real project/activity counts, owner-attention list, paginated projects and activity register, five latest significant events, and a separate history page. History filters project, activity, event and inclusive recorded UTC dates, with 15 records per page. Project pages have a prominent Start activity dialog, activity search, pagination and counts across all records rather than just the current page. Attention previews are bounded and identify when more items exist.
- Activity identity: optional human-readable `display_name`, available from UI and CLI `create --name`. Identifiers remain stable and continue to locate records. Existing records fall back to their identifier.
- Workspace: three desktop columns, compact horizontal workflow indicator, visible simulated mode and status, sticky primary action bar, state-specific More actions, and dialogs for secondary actions requiring input or confirmation. Correction stages without selected findings direct the owner to finding decisions. Explicit invocation and transfer previews remain the sole execution approval paths.
- Documents: navigation groups logical documents by engineering stage, showing one entry per document with its latest revision. Revisions are ordered using recorded run order. Requirements are one logical document across their retained revisions. The latest generated report is selected after a completed invocation, including a repeated report type; revision selection and comparison stay within the selected logical document. Paths, hashes and repository identifiers are expandable details. Markdown continues to disable raw HTML, links and images.
- Review: Findings and Feedback tabs, keyboard tab navigation, feedback across all revisions of the selected document, links back to the commented revision, current status/reason and previous recorded responses. Pending finding decisions remain prominent; associated historical findings remain accessible through their reports. Submitted decision forms become summaries, with an explicit expandable Change decision control where allowed. Pending, approved, rejected, deferred and resolved have distinct labels. Original evidence and impact remain available after resolution/closure.
- History: one collapsed chronological activity timeline combines existing events, run approvals, finding/feedback decisions and human observations. It includes revision reasons, requirements revisions, closure/abandonment reasons, run duration/outcome, changed paths, available usage and report links. New completion events also retain the resulting workflow stage/status. Older feedback events are enriched from existing records for display without rewriting them.
- Reports: new review reports include associated structured findings; acceptance, documentation review and guide review include the full current finding summary. Owner closure reports include all findings, their evidence, impact, decisions, reasons and decision times, plus the closure rationale. The acceptance viewer links to the subsequent owner closure report. Reviewer reports remain immutable: a later owner closure rationale belongs in the separate owner report.
- Terminology: UI labels, maintained CLI help, current architecture/onboarding and relevant policy prose use Decision, Status and Reason. Explicit finding actions are Approve correction, Reject finding, Defer finding and Change decision. Historical command/option aliases and internal JSON fields remain compatible and are not renamed solely for vocabulary. Original historical specifications and implementation reports remain historical evidence.

## Underlying defects and controller corrections

1. `decide()` previously appended the same finding decision repeatedly. An identical decision now raises before saving; the regression checks unchanged state bytes. A legitimate change requires a reason, retains the previous decision in the audit record, and records the new time. Closed/resolved findings remain immutable; decisions from paused/blocked/unsealed states are rejected until the owner resumes/seals.
2. Binding only current input values could allow a previously previewed action to become valid again after an owner changed inputs away and back. New saves increment additive `approval_version`, included in the request digest. A missing version defaults to zero. Decisions, feedback, revisions and pause/resume therefore invalidate outstanding previews. Repeating an already-recorded decision does not mutate this version.
3. New feedback or a changed open-finding decision after final review now returns the activity to an independently approved acceptance/documentation review. Closure cannot silently accept the new inputs. Changing a reviewed plan finding invalidates the plan’s reviewed flag. The existing plan-binding format is retained so unchanged older reviewed plans remain compatible.
4. Structured findings were not incorporated into reviewer Markdown. Generated report supplements now derive from the same structured records used by workflow enforcement. Resolution updates status and resolution linkage, while preserving original evidence, impact, recommendation, affected paths and originating run. Closure summaries include deferred findings rather than silently dropping them.
5. Deferral is a presentation status derived from existing decision/status fields. Internally unresolved mandatory blockers remain blockers even when rejected or deferred. UI/CLI summaries no longer present deferred findings simply as open items awaiting a first decision.
6. Revision reasons were already durable in events but omitted from the expanded execution/decision presentation. The unified timeline renders them, together with all recorded owner decisions and their reasons. Pause reasons submitted through the UI are now retained as well.
7. Inappropriate controls were displayed regardless of state. Views now offer controls for the current state; controller checks still reject forged premature closure, invalid resume, duplicate decisions and invalid replanning. Accepted documentation transfer is shown only for a registered disposable fixture, and still requires its separate explicit preview.

## Findings traceability

“Implemented” below describes source changes and the stated available checks. HTTP/browser verification remains outstanding wherever noted; no visual acceptance is claimed.

| Finding | Implementation / outcome |
| --- | --- |
| INS-001 | Retained isolated Python 3.12 environment procedure; corrected all active onboarding paths to avoid system-site inheritance; clarified online provisioning versus offline verification, supported Python and venv prerequisites. Current `pip check` passes. A fresh online dependency installation was not performed. |
| TST-001 | Investigated installed FastAPI 0.168.0, Starlette 1.10.0, httpx 0.29.0 and AnyIO 4.16.0. Installed Starlette’s source warns when its TestClient falls back from `httpx2` to `httpx`. The dependency deprecation remains. No client replacement, dependency pin/downgrade, warning suppression or new dependency is retained. A dependency transition can be reviewed separately when maintaining supported package versions. |
| UI-001 | **Blocked:** no original approved nexus-n3.com logo exists in the supplied assets. Removed the approximate `<n>` mark; product-name text remains. No recreated logo, remote runtime dependency or unverified substitute was introduced. The approved original asset must be supplied and bundled before branding acceptance. |
| UI-002 | Owner’s same-origin referrer policy preserved. Source inspection confirms exact Host/Origin checks, session capability, CSRF check, bounded form parsing and CSP remain intact. Added normal-form and missing-origin/session/CSRF regressions. Dynamic browser/HTTP validation is blocked here; owner verification required. |
| UI-003 | Registration dialog and onboarding explain `.harness-disposable-fixture`, exact `N3 HARNESS DISPOSABLE FIXTURE v1` content with newline, generator command and explicit marker command for an already disposable repository. Never mark real work as a fixture. |
| UI-004 | Optional display name in shared controller, CLI and creation dialog; list/title fallbacks preserve existing identifiers. Controller legacy/revision test passes; browser presentation pending. |
| UI-005 | Simulated mode beside activity title/status and in persistent site header. No real execution switch added. |
| UI-006 | Comparison options and server validation restrict comparison to revisions of the same logical document. Added UI regression; HTTP execution pending. |
| UI-007 | Human document titles and revision numbers; paths/hashes/baselines are expandable details. |
| UI-008 | Revision requests, requirements revisions and all owner reasons appear in the collapsed timeline. Durability/restart regression passes. |
| UI-009 | Latest completed run determines initial report selection rather than artifact-map insertion order; grouped revision navigation. Added UI regression; HTTP execution pending. |
| UI-010 | New review Markdown includes structured findings and original evidence/impact. Controller report regression passes. Existing immutable reports are not rewritten. |
| UI-011 | Controller rejects duplicate decisions without persistence; legitimate changes retain history and require a reason. Controller regression passes; HTTP replay regression added, execution pending. |
| UI-012 | Original finding fields remain intact after acceptance and closure; reviewer and closure summaries include them. Controller regression passes. |
| UI-013 | Deferred status is explicit in UI, CLI and summaries; summaries replace initial decision forms, Change decision remains available only where permitted. Deferred mandatory findings cannot bypass acceptance. Controller regression passes. |
| UI-014 | Acceptance review includes resolution summary; final owner closure report includes full findings and rationale. Controller regression passes. Earlier acceptance review is not rewritten with a later owner decision. |
| UI-015 | State-appropriate primary/secondary controls, conditional fixture transfer, controller rejection of inappropriate mutations. Controller enforcement regression passes; browser controls regression pending. |

### Consolidated UX requirements (UX-001–UX-023)

The supplied brief consolidates those IDs into sections 2–4 without giving each numbered UX item an individual definition. The mapping below follows those explicit requirements rather than inventing individual ID descriptions.

| Brief requirement family | Delivered source / verification limit |
| --- | --- |
| Dashboard/project registration and activity overlays, real counts, bounded recent events, manageable lists | `dashboard.html`, `project.html`, `history.html`, pagination/filtering in `web.py`; UI regression added, browser/HTTP verification pending. |
| Activity identity, mode/status, progression, persistent action bar and secondary dialogs | `activity.html`, `factory.css`, `factory.js`, state-based presentation controls; template compilation passes, visual behaviour pending. |
| Stage-grouped logical document navigation, latest revision/report, previous revisions, same-document comparison | `web.py` document enumeration/selection and `activity.html`; new HTTP regression covers these behaviours but is blocked in final environment. |
| Focused safe Markdown viewer with technical details expandable | Existing safe renderer preserved; new viewer structure and revision controls; existing malicious-Markdown regression retained, HTTP execution blocked. |
| Contextual Findings/Feedback, previous responses, decision summaries and statuses | Context projections in `web.py`, panel tabs/forms in `activity.html`, controller decisions and derived status; controller regressions pass, visual verification pending. |
| One expandable history containing runs, approvals, feedback, revisions and owner outcomes | Timeline composition and collapsed history in `activity.html`; persisted reasons/decisions covered by passing controller regressions. Browser expand/collapse, links and long histories need owner checks. |
| Responsive layout, keyboard access and persistent controls during long reading | CSS desktop/tablet/mobile layouts, native dialogs, labelled fields and keyboard tab navigation; browser verification remains outstanding. |

## Architecture and compatibility decisions

FastAPI, Jinja2, HTML/CSS and minimal vanilla JavaScript remain. No frontend framework, database, second workflow engine, provider integration, new runtime/test dependency, migration tool or additional persistent service was introduced. Python package constraints and execution backends are unchanged. The CLI and UI use the same controller. Real Codex remains unconditionally disabled.

`display_name`, `approval_version`, decision timestamps and additional event fields are additive JSON fields. Missing names/versions have fallbacks. Existing internal finding/feedback fields and IDs remain. The five controller regressions include an older activity without a display name/version and an older reviewed plan binding. Existing immutable reports and original evidence are preserved; report supplements apply to new reports only. Legacy feedback command and option spellings still work, while current help uses `feedback-status --status`.

The two vocabulary changes in governance policy text change the normal process digest. Existing activity records are still readable, but an activity bound to the earlier policy digest must explicitly replan before another invocation, as the existing process-change safeguard requires. No automatic rebaseline or approval bypass was added. Existing runtime preview tickets are never reusable after server restart.

The UI paginates rendered lists, but the existing file-based overview still reads project/activity JSON records when assembling summaries. No database or speculative indexing layer was added. Very large workspaces may need a separately assessed performance improvement.

## Changed files

Compared with the preserved supplied-checkout snapshot (not a Git diff):

- `README.md`
- `docs/architecture.md`, `docs/onboarding.md`, `docs/ui-onboarding.md`
- `docs/2026-12-15-ui-refinement-implementation-report.md` (new)
- `policies/approval.md`, `policies/review.md` (terminology only)
- `src/engineering_harness/workflow.py`, `web.py`, `cli.py`
- `src/engineering_harness/ui/templates/base.html`, `dashboard.html`, `project.html`, `activity.html`, `macros.html`, `history.html` (new)
- `src/engineering_harness/ui/static/factory.css`, `factory.js`
- `tests/test_ui.py` (original fixture/client and existing tests retained; three focused UI regressions added)
- `tests/test_ui_refinement.py` (five focused controller regressions, new)

## Actual verification

Environment: existing isolated `.venv`, Python 3.12.13, pytest 9.2.0. No packages downloaded. Only disposable repository fixtures and simulated backends were used. No real agents, live infrastructure, operational guide commands or real target repositories were exercised. No delivery commit, push, merge, deployment or publication was performed. Existing test fixture preparation creates its own local disposable Git history; that is separate from application delivery or real target Git operations.

| Check | Actual result |
| --- | --- |
| `python -m pip check` | **Passed:** No broken requirements found. Pip also reported its unavailable home cache; no package installation was attempted. |
| `python -m pytest --ignore=tests/test_ui.py` | **30 passed, 1 skipped in 19.50 seconds**. Includes all five new controller regressions and existing engineering/documentation/operations, CLI, approval and repository tests. Final captured log: `/tmp/n3-ui-refinement-supported-suite.log`. |
| Existing `test_offline_boundary_probe` | **Skipped**, not passed: `bwrap: loopback: Failed to create NETLINK_ROUTE socket: Operation not permitted`. OS-boundary acceptance remains unestablished. |
| `python -m pytest --collect-only -q` | **39 tests collected**, with one retained Starlette dependency deprecation warning. Collection does not establish execution. |
| Full maintained `python -m pytest` | **Could not complete in this runner.** The initial attempt stalled entering the UI fixture. A final bounded diagnostic invocation again stalled there; no UI assertion result was reached. It was terminated after 30 seconds, with a forced kill three seconds later (exit 137). This is an interrupted/environment-blocked run, not a reported assertion failure or passing full suite. |
| `python -m compileall -q src tests` | **Passed.** |
| Jinja template compilation | **All nine templates compile.** This is syntax validation, not browser rendering or dynamic request verification. |
| Current CLI help | `activity --help` and `activity feedback-status --help` inspected: primary help uses current terminology. |
| Browser visual walkthrough | **Not performed.** No available connected browser-control tool; local socket restrictions prevent relying on a loopback UI session. No sandbox bypass, security weakening or browser-automation dependency was introduced. |

### HTTP test restriction and evidence

A minimal local diagnostic successfully created `socket.socketpair()` but `a.send(b'x')` raised `PermissionError: [Errno 1] Operation not permitted`. The bounded full-suite faulthandler trace shows the main thread waiting through AnyIO `start_task_soon` in `starlette.testclient.TestClient.__enter__`; the event-loop thread is waiting in the selector. The stall occurs before application HTTP assertions. Diagnostic log: `/tmp/n3-ui-refinement-full-suite.log` (temporary evidence, not a maintained prerequisite).

Before the owner’s latest instruction, an async-client experiment and a temporary event-loop timer experiment had run eight UI scenarios successfully. Those experiments are not accepted as verification of the final maintained TestClient suite. They were discontinued; the original FastAPI TestClient setup was restored. No timer workaround, alternative client or sandbox exception is retained in the application or maintained tests. Final verification uses the unchanged client and documents the environmental blocker.

Affected final tests in `tests/test_ui.py` — **all eight require execution outside this sandbox**:

1. `test_ui_engineering_and_shared_feedback`
2. `test_ui_documentation_and_operations`
3. `test_stale_preview_and_http_boundary`
4. `test_safe_render_and_interrupted_state`
5. `test_ui_review_revision_and_shared_lock`
6. `test_grouped_documents_latest_report_and_contextual_feedback`
7. `test_dashboard_history_pagination_and_activity_names`
8. `test_browser_form_security_and_decision_replay`

The final supported run has **zero failing assertions**. That does not resolve the eight blocked HTTP tests, the skipped boundary probe or visual acceptance. No successful final full-suite result is claimed.

## Owner verification outside the Codex sandbox

From the existing source checkout in the isolated environment, use the standard commands without a workaround:

```bash
source .venv/bin/activate
python -m pip check
python -m pytest
```

For focused HTTP verification:

```bash
python -m pytest tests/test_ui.py
```

If the OS-boundary probe remains skipped, record its local reason and retain the disabled real-provider boundary. The Starlette warning may remain; do not treat it as an application assertion failure or silently suppress it. No network package operation is part of these verification commands.

### Recommended manual checks

Use only a fresh disposable fixture, following updated onboarding:

```bash
export DEMO_ROOT=$(mktemp -d)
export HARNESS_HOME="$DEMO_ROOT/workspace"
python examples/create_fixture.py "$DEMO_ROOT/target"
harness ui
```

1. Open `http://127.0.0.1:8765/`. Use Register project, supply the generated target path and select the disposable-fixture checkbox. Check normal submission with the exact loopback origin, keyboard focus inside the modal, Escape/cancel and focus return. Verify empty and populated dashboards, counts, five-event bound and project/register pagination.
2. Open the project and Start activity modal. Create an engineering activity with a readable name, stable identifier and `examples/requirements.md`. Confirm identifier fallback on an older activity. Inspect visible mode/status, horizontal progression and More actions.
3. Preview and explicitly approve each simulated stage separately. After completion, confirm the relevant new report is selected. Request a revised plan with a reason; verify one navigation entry per logical document, previous revisions, default same-document comparison and durable reason history.
4. Inspect the Findings/Feedback tabs. Comment on a plan revision, review its previous responses and links to the original revision, then select an unrelated document and check contextual feedback. Confirm original review evidence/impact remains visible after acceptance. Submit each finding decision once; replaying the same request must not add another decision. Change a permitted decision with a reason and check history. Deferred optional findings must show deferred; deferring a mandatory regression must not allow closure.
5. Complete selected correction, acceptance and owner closure. Verify resolution summaries and closure rationale, retained original review report, and complete collapsed timeline with approvals, duration, changed files, unavailable usage and report links. Check no invalid closure/resume/transfer controls are offered and forged invalid actions are refused.
6. Complete documentation drafting/review/closure and a separately previewed new Markdown fixture transfer. Then create a context-only project, generate an operational guide, record a fictional blocked step, request/approve assistance and close with a human-reported outcome. Do not execute guide commands. These workflows passed controller tests but still need the outstanding manual UI walkthrough.
7. Verify History filters (including inclusive UTC dates), page links preserving filters, old events, long documents and long lists. On desktop check three columns and sticky actions throughout scrolling. On tablet/mobile check readable stacking, tabs, document menus, dialogs and comparison without destructive overflow. Check keyboard navigation and focus/contrast manually.
8. Supply the actual approved nexus-n3.com logo asset and verify the eventual local bundled asset separately; the current text identity does not satisfy branding acceptance.

## Outstanding requirements and limits

- UI-001 original approved logo asset remains unavailable; branding acceptance is blocked.
- TST-001 dependency warning is investigated and retained. No dependency/client change is required to explain the runner’s separate socket restriction.
- The eight HTTP UI regressions, safe real-browser form submission and all visual/responsive/accessibility checks need owner execution outside the sandbox. Documentation and operational-guidance manual UI verification remain outstanding.
- Existing historic reports are intentionally not rewritten to contain new supplements. Their retained structured findings and owner history remain accessible in the workspace.
- Original and current simulated results establish local controller behaviour only. They are not actual engineering evidence or proof of real provider isolation.

Implementation stops here for independent review. Real Codex integration remains a separate activity. No commit, push, merge, deployment or publication is authorised or performed by this delivery.
