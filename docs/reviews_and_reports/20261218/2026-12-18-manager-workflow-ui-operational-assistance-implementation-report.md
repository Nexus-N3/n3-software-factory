# Manager workflow, UI and operational assistance — implementation report

| Field | Value |
| --- | --- |
| Date | 18 December 2026 |
| Status | Implemented and locally verified; independent review and Manager acceptance pending |
| Authority | Manager authorisation of WP1–WP6 and the four resolved decisions in the current commission |
| Controlling assessment | [Consolidated assessment](2026-12-18-manager-workflow-ui-operational-assistance-assessment.md) |
| Controlling plan | [Consolidated implementation plan](2026-12-18-manager-workflow-ui-operational-assistance-implementation-plan.md) |
| Operational boundary | Disposable local fixtures only; genuine activity, target and existing Factory processes unchanged |

## 1. Delivered corrections

The Factory now separates current activity guidance from historical execution outcomes and technical evidence. Its activity overview reports the objective, stage, completed milestones, current request, prerequisite evidence and next action without invoking a specialist. Project configuration is separate from Factory Settings and uses the same forms inside contextual activity dialogs. Dependency provisioning retains its identifiable clarification until explicitly resolved, with an optional combined approval when its other prerequisites are satisfied.

The confirmed execution race is corrected at its source: state reading no longer performs recovery, activity GET rendering no longer calls a command preview, and explicit interruption verification requires the controller guard. The UI distinguishes startup, active supervision, result finalisation and an incomplete execution requiring explicit verification. A missing event or failed poll cannot authorise recovery.

Ask the Factory receives current controller context, actual available action identifiers, diagnostic freshness/results, engineering references, recent decisions, selected history and maintained operational guidance through the actual provider prompt. Answers use the existing document viewer. Follow-up questions bind the selected exchange; explanations do not become Manager direction. Assistant action references and proposed resource configuration are validated before they can become actual application controls or a separately approved configuration change.

No framework, additional specialist, chat service, database, scheduler, parallel invocation capability or new deployment mechanism was introduced.

## 2. Status against work packages and findings

| Package | Delivered implementation | Verification / practical limit |
| --- | --- | --- |
| WP1 — Execution observation and recovery | Pure state reads; explicit guarded recovery; command access refuses unresolved running records; read-only review eligibility; controller/supervisor identity and lock observations; finalising state; no reload loop on an interrupted candidate | Deterministic GET/startup interleaving regression; existing cancellation, descendant, recovery, CLI and OS-boundary tests. No real specialist invocation was used |
| WP2 — Current activity and actions | Shared read-only `current_activity` projection used by activity, dashboard/project rows, CLI activity status and assistant context; current next action, completed milestones, resolution provenance and changed write-layout explanation | Fixture current/history checks; original documents remain unchanged. An observation can become stale, so every mutation still revalidates its own bound inputs |
| WP3 — Clarification and provisioning | Bounded typed request metadata; legacy narrative classification; retained human-action request and prerequisite progress; explicit separate or combined resolution; no repeated provisioning requirement; continuation/resume cannot bypass an outstanding request | Both resolution paths exercised through protected HTTP endpoints; preserved plan/run/report/source assertions; stale/duplicate decisions rejected |
| WP4 — Project configuration in context | Project settings route and prominent project action; old project-settings URL redirect; shared environment/compatibility components in large activity dialogs; structured path/resource-variable editors; validated activity/document return and focus restoration | Actual Chrome overlay editing/save/diagnose/verify/accept interactions; Escape and return-button focus checks. The diagnostic/provider responses were synthetic |
| WP5 — Evidence and UI consistency | Concise request panel; links to original reports; technical sections collapsed; selected artifact loading and bounded viewer/full export; readable rationale fields; consistent next-action buttons; provisioning file summary and evidence below its approval | Large lockfile browser scenario and screenshots; existing UI/render/security regressions. Final human usability judgement remains outstanding |
| WP6 — Operational assistance | Fixed implemented-action guidance, bounded current context and report selection, operational documentation, actual prompt projection, validated response metadata/proposals, selected-exchange follow-up and return to current activity | Prompt assertions and scripted replies/proposals, including unsafe/unknown references. Genuine model answer quality was not exercised |

| Commissioned finding | Result |
| --- | --- |
| EX-01 | Corrected the GET/startup recovery mutation and separated read-only observation from explicit recovery |
| ENV-02 | Current diagnostics, resource editing, fixed action guidance and optional reviewed assistant proposals now support preparation without automatic grants or installation |
| UX-03 | Current position, milestones, next action and legacy/explicit resolution are shown independently of historical `needs-clarification` outcomes |
| UX-04 | One explanation surface in the document viewer, original question, selected-exchange follow-up, retained exchanges and return to current activity |
| UX-05 | Removed open reports/raw evidence from the response form; added deferred evidence inspection, bounded export and concise provisioning decisions |
| UX-06 | Typed human-action lifecycle, actual prerequisite controls, explicit resolution, combined approval where eligible and separately approved continuation |
| UX-07 | Separated project/global configuration and reused shared project forms in contextual overlays; applied shared field/action/evidence presentation styles |
| AF-01 | Added authoritative operational context and implemented controls to the actual prompt, deterministic guidance when AI is unavailable, validated references/proposals and retained follow-up |

“Delivered” describes implemented behaviour and the verification below. It does not claim independent review, genuine native compatibility acceptance or final Manager acceptance.

## 3. Significant implementation decisions

### Execution and read/write boundaries

[`Harness.state`](../../../src/engineering_harness/workflow.py#L427) is now a read, not an implicit interruption-recovery operation. Commands use an idle-state check; [`recover_interrupted`](../../../src/engineering_harness/workflow.py#L441) requires explicit guarded access. Existing web and CLI recovery controls call that operation deliberately. CLI status/history and page rendering cannot silently change an incomplete run into recovery state.

Activity rendering uses a read-only eligibility predicate rather than `review_bypass_preview`. The full eligibility/source/approval validation still occurs in its existing guarded POST preview. Native execution still persists the approved running record before spawning. A controller PID/start identity supplements the existing supervisor identity; lock observation and a local executing-run marker distinguish preparation/finalisation from genuinely unowned records. Legacy running records remain readable without fabricating a controller identity. Unknown identity or termination never establishes safe repository reconciliation.

The transport supervisor, descendant cleanup, verified signalling, fixed role authority, native resource/network policy and exact invocation approval mechanisms were retained. Recovery still refuses a live matching supervisor. An interruption candidate remains a read-only observation until the Manager explicitly checks it. Cancellation remains a request, and unknown cleanup retains the existing bound stop-statement/reconciliation gates.

### Clarification decisions and diagnostic freshness

The specialist result contract adds a bounded `manager_requests` array with at most one answer, decision or human-action request. Environment/dependency subjects require a human-action classification. Historical accepted results do not need the new metadata. Older active narrative requests can be classified explicitly using their instructions and a Manager reason; previously resolved historical requests are not reopened.

Provisioning acceptance binds the original request, current stage, resource/environment evidence, exact changes and approval version. It retains the clarification unless the Manager positively approves an eligible combined resolution. Otherwise its accepted input is recognised while the remaining steps stay visible; a second provisioning approval is not required. Explicit resolution binds current prerequisite evidence and snapshots. The resolution enters existing response/direction history as a Manager decision, while the specialist's original report/result remains retained. That explicit human response is distinct from an explanatory assistant answer.

Configured runtime-dependent native writes now require current passing configured diagnostics. Environment/dependency action resolution also checks refresh/startup evidence as applicable. Empty/unconfigured tools are not success, and unconfigured environments are not falsely labelled stale. The UI distinguishes configuration, host availability, restricted startup, human provisioning, application validation and browser acceptance. Safe read-only explanations do not acquire a new environment prerequisite.

### Configuration and assistance authority

[`manager.py`](../../../src/engineering_harness/manager.py) contains a fixed action catalogue and bounded request validation, not a configurable workflow engine. [`current_activity`](../../../src/engineering_harness/workflow.py) derives progress and actionable context from existing records/evaluators. It retries an observation if the activity approval version changes during reading. Mutations continue to revalidate their exact inputs under the existing guards; the projection itself grants no authority.

`/projects/{project}/settings` owns project configuration. `/settings?project=…` redirects there; global `/settings` contains global matters. The activity overlay uses the same project components and protected handlers. Its return reference is constructed from validated project/activity/document identifiers rather than an arbitrary redirect URL. Path and variable rows enhance the original form fields; deterministic canonical-path, variable allowlist, sensitive-location and grant validation remain authoritative.

An assistant resource proposal passes the same prospective validator as manual configuration, then receives a bound current-to-proposed preview. It cannot grant access upon generation. The Manager separately approves saving the resources and separately requests diagnostics. Invalid proposals retain the explanation with a validation warning and grant nothing. Unknown/unavailable action references cannot become controls; clicking a valid control still uses its actual current controller operation and approval.

The assistant prompt receives bounded relevant report/project excerpts and a common current-state envelope instead of raw invocation evidence/lockfiles. Full exact approved inputs remain in private request evidence. Source references identify requirements/reports and their revisions. Maintained operational guidance from `docs/ui-onboarding.md` supplements the fixed control descriptions. Selected follow-up exchanges remain available even beyond the ordinary recent-exchange window.

### Evidence and interaction hierarchy

Run metadata is displayed without eagerly loading every historical artifact/request. One allowlisted artifact is loaded when selected in the existing viewer. The display bound is 200,000 bytes; a separately selected full export preserves original bytes up to 32 MB. Larger evidence stays in private storage and produces an explicit export-bound message. Raw transport jobs/credentials and arbitrary workspace paths are not exposed.

The original specialist request and its instructions lead the clarification interaction. Supporting reports are links, and raw evidence is not classified as “outstanding questions.” Newly generated explanations open in the viewer; no second full-text explanation is rendered above it. Current Manager-disposed findings remain visible when an explanation is selected, preserving the distinction between a Manager disposition and independent resolution.

Final screenshot review led to one additional presentation correction: provisioning now shows a concise file/change/size table rather than raw fingerprint JSON, optional detailed evidence follows the approval form, and the form no longer sticks over evidence. Existing Nexus assets, colours and typography remain in use.

## 4. Files and components changed

| Area | Files |
| --- | --- |
| Controller and shared operations | `src/engineering_harness/workflow.py`, `storage.py`, `cli.py`; new `manager.py` |
| Provider context/result contract | `src/engineering_harness/backends.py` |
| Web adapter | `src/engineering_harness/web.py` |
| Existing templates | `ui/templates/activity.html`, `manager_controls.html`, `macros.html`, `preview.html`, `project.html`, `settings.html` |
| Shared project components | New `ui/templates/compatibility_panel.html`, `environment_panel.html`, `project_configuration.html`, `project_settings.html` |
| Browser presentation | `ui/static/factory.js`, `factory.css` |
| Maintained tests | `tests/test_approvals.py`, `test_compatibility.py`, `test_engineering_validation.py`, `test_execution.py`, `test_manager_usability.py`, `test_oa15_26.py`, `test_operational_acceptance.py`, `test_ui_documents.py`, `test_ui_refinement.py` |
| Maintained guidance | `docs/onboarding.md`, `docs/ui-onboarding.md` |
| Review evidence | This report and [rendered fixture evidence](manager-workflow-ui/browser-results.json), with screenshots linked below |

No application dependency was added. Root `agents/`, `policies/`, `templates/` and `workflows/` were not changed. The assessment/plan documents remain the controlling historical references and were not rewritten as implementation history.

## 5. Automated validation

The maintained full suite was run outside the restricted development sandbox so its existing HTTP, snap-runtime and OS-namespace fixture checks could execute:

```text
python -m pytest -q
402 passed, 1 warning in 493.32s (0:08:13)
```

The warning is the existing Starlette TestClient/httpx deprecation. No package installation or change to the test client was made to suppress it. No tests were skipped in that full run.

An earlier integrated full run produced 395 passed and seven failures. One identified the retained-finding visibility regression caused by automatically selecting an explanation; the adapter was corrected. Other failures concerned deliberately changed implicit-recovery, startup, lazy-evidence and settings expectations, plus an incomplete browser-form DOM stub. The assertions were adjusted to preserve the intended guarantees: reads remain unchanged, startup requires actual execution evidence, complete approval evidence remains inspectable on demand and project settings are separate. All affected focused reruns passed before the successful full run.

New focused coverage exercises the GET/startup interleaving, both complete human-action resolution paths through protected HTTP endpoints, saved-resource freshness, retained engineering/report bindings, actual provider prompt context, unsafe proposals, unknown references and explicit follow-up origin. Existing native tests use trusted fake executables/disposable repositories; their results are not native-model or genuine installed compatibility evidence.

After the full run, screenshot review prompted the provisioning-only HTML/CSS correction described above and a small read-only display correction distinguishing unconfigured from stale environments. Final UI/current-state focused results are recorded in the completion section below. `python -m compileall -q src tests` and `git diff --check` also passed. No extra maintained test runner, browser dependency or test framework was introduced.

## 6. Practical browser verification

Chrome headless drove an isolated Factory on loopback port 8879 with a new disposable project. Runtime diagnostics and write-boundary assessments in that server were explicitly synthetic fixtures. A temporary DevTools driver exercised the actual rendered application, JavaScript enhancements, protected HTTP forms, redirects and dialogs. No browser connection to the existing Factory or real activity was made.

The walkthrough:

1. Opened an implementation-stage dependency request with large retained reports and a roughly 128 KB generated fixture lockfile.
2. Opened the large project overlay, checked structured resource rows, closed it with Escape and verified focus returned to the triggering activity control.
3. Edited a narrow public fixture resource variable, approved saving it, and verified return to the same activity with the dialog reopened and the saved value retained.
4. Explicitly ran fixture diagnostics, verified and separately accepted the fixture write layout, then returned to the activity with focus restored.
5. Reviewed exact provisioning evidence, accepted provisioning while retaining the request, then separately previewed and explicitly resolved the request.
6. Confirmed the activity remained at implementation, the clarification was resolved, and no continuation invocation had launched.
7. Inspected desktop and 720-pixel layouts; the latter had no horizontal page overflow.

The final [browser measurements](manager-workflow-ui/browser-results.json) record no open question/evidence panels in the primary flow. Detailed reports/lockfile remain inspectable. Measurements describe this fixture and viewport, not a universal page-length guarantee. The request panel follows the current-state/next-action overview; the primary next action is available without requiring the Manager to read every report.

Rendered evidence, all synthetic:

- [Current implementation position](manager-workflow-ui/desktop.png)
- [Project configuration overlay](manager-workflow-ui/overlay.png)
- [Provisioning decision and evidence hierarchy](manager-workflow-ui/approval.png)
- [Narrow layout](manager-workflow-ui/narrow.png)

These are rendered/programmatic browser interactions and visual inspection, not final human usability acceptance. A complete Tab traversal, actual 200% browser zoom, screen-reader use, browser history variations and every application screen were not independently exercised in Chrome. Existing maintained tests cover the other template/lifecycle/security paths; the Manager should perform the human checks below.

## 7. Preservation and compatibility evidence

A read-only baseline was taken before implementation for 90 files: the hashed Factory process assets, selected genuine project/activity records and retained evidence excluding scratch, and the genuine compatibility index. All 90 hashes were unchanged at completion. The temporary detailed checkpoint is `/tmp/factory-implementation-preservation.json`; no private activity records were copied into source control. This is a monitored-file preservation check, not an exhaustive audit of the host filesystem.

Disposable lifecycle tests additionally compare retained report bytes, reviewed plan binding, requirements/stage, run history, artifacts and source around provisioning and resolution. A failed or duplicate approval cannot consume a second invocation or silently discard the clarification. Previously recorded clarification/provisioning responses remain provenance-labelled legacy resolutions; new metadata is not written retrospectively.

No mutation operation was directed at `/home/mike/Desktop/apps/dev/beyond-the-interface` or its genuine activity. Its implementation stage, reviewed plan, completed preparatory source changes and recorded provisioning remain untouched. Its environment profile still has revision 3 with revision-2 diagnostic evidence; no results were fabricated, provisioning rerun or old clarification reopened.

The engineering process definitions remain byte-stable, so presentation/assistance changes do not replace their reviewed process hashes or require a new project plan. Provider code and its structured response contract did change. The existing native compatibility fingerprint correctly invalidates earlier installed/target acceptance and associated diagnostic freshness. Those acceptances were not overwritten or transferred to the new contract. Fresh owner-requested verification and acceptance are required after loading the update; they were not performed against the genuine installation during development.

## 8. Acceptance coverage and remaining limits

| Planned scenarios | Evidence / remaining acceptance |
| --- | --- |
| 1–2: healthy execution, genuine interruption/recovery | Maintained interleaving, supervisor/cancellation/cleanup, guarded recovery and progress tests; no genuine specialist run |
| 3–9: current position, human action, environment, provisioning, write renewal, resolution and history | Both HTTP fixture paths, current-state assertions and actual browser interaction; genuine activity remains untouched |
| 10–12: large evidence, project settings and consistent controls | Large-lockfile browser flow, screenshot inspection, separate route/shared-component tests and 720px overflow check; complete human application-wide/zoom acceptance remains |
| 13–14: operational questions and follow-up | Actual prompt/context assertions, scripted replies, validated references/proposals and selected-exchange history; actual model answer quality remains unverified |
| 15–16: authority and record preservation | Full maintained security/approval/native-fake/fixture checks; monitored genuine files unchanged; existing process assets unchanged |
| 17: existing-stage continuation | Disposable preservation and continuation-ready preview evidence; actual Beyond the Interface continuation is reserved for the Manager after acceptance |

No known failing maintained check remains. The application cannot deterministically prove an AI's narrative correctness; implemented controls constrain its context, links, proposals and authority, while genuine answer quality still needs separately approved operational acceptance. Environment identity checks intentionally do not crawl every installed package; the Manager must continue to refresh approved resources after in-place updates. Tool startup is not dependency completeness or final browser acceptance.

There is no claim of real model execution, current installed native compatibility, external package validation, production deployment or independent final usability acceptance. No new Manager decision about scope/process incompatibility was needed because hashed engineering definitions were preserved. Independent review may identify corrections; those remain a separate activity as commissioned.

## 9. Concrete owner loading and acceptance instructions

After independent review, any authorised corrections and Manager acceptance:

1. Ensure existing Factory invocations have stopped normally. The owner should stop and reload the existing UI using their normal launch mechanism; development did not stop/restart it. Do not recover or recreate Beyond the Interface merely to load the software update.
2. Use the existing environment/workspace and this checkout. For the verified local editable entry point, an equivalent explicit launch is:

   ```bash
   /home/mike/Desktop/apps/dev/N3-Software-Factory/engineering-harness/.venv/bin/harness \
     --home /home/mike/.local/share/n3-engineering-harness \
     --process-root /home/mike/Desktop/apps/dev/N3-Software-Factory/engineering-harness \
     ui --port 8765
   ```

   This is an owner instruction, not a command executed during this implementation. Do not start a second server on an occupied port or change the workspace to make readiness appear successful. No dependency installation is required by these changes.
3. Open global **Factory Settings**, verify installed Codex compatibility, inspect the new assessment and explicitly accept it. This approves the installed contract only; it does not authorise a specialist.
4. Perform human acceptance with a disposable project first: use the human-action steps, configuration overlay, diagnostics and changed write-layout verification/acceptance; test both retained and combined resolution, large evidence, an explanation/follow-up, cancellation/recovery and rejection of stale approvals. Check desktop/laptop, actual 200% zoom, narrow layout, Tab order, Escape, error recovery and document/scroll return.
5. Once the update is accepted, inspect the paused genuine Beyond the Interface activity. Its old clarification should remain resolved and its stage implementation. The stale diagnostic evidence must still be shown accurately. Through **Project environment**, explicitly run current configured diagnostics against the existing approved resources. Do not reinstall dependencies or rerun provisioning solely for this update.
6. Through **Verify write access**, verify and separately accept current target compatibility as required for the updated installed contract/layout. This should preserve the existing reviewed plan, original work and provisioning. If the application proposes replanning because of an unexpected definition change, stop and inspect the specific cause rather than replacing hashes or recreating the activity.
7. Review a new implementation preview: existing plan/scope, retained preparatory changes, accepted human inputs, current diagnostics and current compatibility should be identified. No invocation starts until the Manager explicitly approves it. Genuine continuation remains the Manager's separately authorised operational step after acceptance.

## 10. Completion checks

Following the final provisioning HTML/CSS adjustment:

```text
python -m pytest -q tests/test_manager_usability.py tests/test_oa15_26.py tests/test_ui.py
57 passed, 1 warning in 157.46s
```

Following the small unconfigured-environment display correction:

```text
python -m pytest -q tests/test_manager_usability.py::test_activity_get_during_startup_never_recovers tests/test_manager_usability.py::test_assistant_references_proposals_and_followup_are_reviewable tests/test_ui_documents.py
13 passed in 9.96s
```

The final Chrome walkthrough was repeated on a fresh fixture with those corrected templates. Its 1440 × 1000 viewport showed the provisioning decision form beginning at y≈660, with no open technical panels; the page height was ≈1393 rather than expansion to the lockfile's thousands of lines. The original request panel began at y≈1026 after the overview/primary next action, with zero open question-report panels. Escape restored focus, settings actions returned to the same activity, separate resolution completed, and 720px layout had no horizontal page overflow. The linked screenshots/JSON were refreshed from that final run and visually inspected.

All 90 monitored preservation hashes remained unchanged. Relative report/evidence references resolved, compilation and `git diff --check` passed, and only the commissioned source/tests/guidance/report/evidence files changed. The temporary fixture servers and Chrome processes started for this work were stopped; existing Factory processes were not operated. No Git staging, commit, push, PR or deployment was performed.

Implementation and validation stop at this report. Independent review, final acceptance, genuine compatibility reverification and genuine activity continuation remain separate owner-authorised steps.
