# Manager workflow, UI and operational assistance — consolidated implementation plan

| Field | Value |
| --- | --- |
| Date | 18 December 2026 |
| Status | Proposed; implementation requires separate Manager authorisation |
| Basis | [Consolidated assessment](2026-12-18-manager-workflow-ui-operational-assistance-assessment.md) |
| Objective | An understandable, independently usable Factory that preserves human engineering authority |
| Delivery boundary | Existing local Python application, three workflows, current native execution boundary |

## 1. Correction strategy and success criteria

Repair the execution read/write race first. Then give both interfaces and Ask the Factory one deterministic account of the current activity, prerequisites and available actions. Connect existing provisioning, environment and compatibility operations into an actionable clarification journey. Separate project configuration from Factory Settings, expose shared project components in activity overlays, and finish the evidence/interaction hierarchy across the application.

Success means a Manager can explain the activity's objective, completed work, remaining work, active request and next action from the activity view; complete a dependency-provisioning interruption without losing the activity; and resume the existing stage only through a separately approved invocation. Real execution, approval and evidence remain authoritative in the controller. Historical reports remain historical even when selected for reading.

Reuse the existing controller, locks, run evidence, report viewer, approvals, operational assistant and UI components. Add only bounded data and helpers needed for the identified behaviour. Do not introduce a workflow engine, chat subsystem, additional specialist, database, scheduler, frontend framework or generic task platform. The following packages are implementation units, not new administrative stages or additional routine Manager approvals.

## 2. Intended Manager journey

### Activity overview

At the start of the activity page, present:

- **Objective:** the Manager's activity title and a concise excerpt from the sealed objective, with access to the full requirements. Use supplied text; an AI summary is unnecessary for routine display.
- **Current position:** engineering stage, active execution if any, completed milestones and outstanding engineering work. “Implementation — preparatory files created; application implementation remains” is appropriate to the assessed checkpoint.
- **Manager action:** one prominent current action, its reason and consequence, with remaining prerequisites nearby. Separate “ready to review an invocation” from “implementation verified” and from “environment checks current.”
- **Recent change:** a short confirmation after a decision, identifying what it resolved and what still remains.

Historical run outcomes, reports and detailed technical evidence follow this overview. A historical `needs-clarification` result should say that the run requested clarification and link to its later resolution; it must not become the current activity headline after resolution. The unchanged historical report retains its original words and source snapshot.

### Dependency provisioning example

The outstanding request is shown as “Install application dependencies,” retaining its specialist request, originating run, implementation stage and supplied command. Each step shows what is required, why, how, its current evidence/completion and what follows. Display the next incomplete step prominently and completed steps compactly. Do not require the Manager to tick every deterministic step manually.

| Step | Interaction and authority | Completion basis / next consequence |
| --- | --- | --- |
| 1. Install dependencies | Show specialist instructions and repository location; Manager runs them outside specialist execution under their own authority | Record the human statement; resulting repository/environment observations remain subject to review. A statement alone does not accept a lockfile or prove packages work |
| 2. Refresh environment | Open **Project environment** overlay; review and save current resources/setup, including in-place resource update acknowledgement | Existing environment revision advances and prior affected evidence/previews becomes stale |
| 3. Verify environment | Explicit **Run diagnostics** action uses configured restricted `--version` checks; concise results and bounded outputs | Current passing required checks satisfy startup verification; application/package/browser validation remains distinct |
| 4. Accept provisioning | **Review provisioning** opens exact changed-file summary and selectable diff/content evidence; explicit bound approval | Updates expected snapshots and records human input, retaining work, plan, stage and findings. Keep the clarification open if required verification/acceptance remains |
| 5. Renew write compatibility | **Verify write access**, then existing explicit acceptance of the displayed successful assessment, within the activity overlay | Explain the actual boundary change, for example `node_modules: absent → directory`; no engineering work or invocation is authorised |
| 6. Resolve clarification | **Resolve clarification** summarises the original request, accepted provisioning and current prerequisite evidence; explicit Manager confirmation | Records resolution against that request and returns to the same engineering stage, awaiting separate invocation approval |
| 7. Continue implementation | **Preview implementation** presents current scope, authority, inputs and remaining work | Only a separate exact approval launches one specialist invocation |

Some actions can be performed earlier: if write compatibility is already valid for the provisioned layout, the same provisioning approval may explicitly include clarification resolution. Make that effect a positive Manager choice and label it **Accept provisioning and resolve clarification**. This combines two related effects in one decision without making independent write acceptance or invocation approval implicit. If prerequisites are incomplete, accept provisioning once, show the next requirement, and later resolve without repeating provisioning approval.

An unresolved action request stays identifiable throughout, including after Ask the Factory, navigation, a failed diagnostic, a canceled overlay or a server reload. Accepting provisioning does not automatically mean a diagnostic passed. Historical provisioning acceptance under the old product remains valid historical authority; do not retrospectively demand the new combined approval.

## 3. Shared state and interaction design

### One read-only current-state projection

Add a small shared projection near existing `Harness.progress`, `provider_readiness` and `recovery_readiness`. Keep formatting helpers in `presentation.py` and HTML in the web adapter. It should return, from a consistent observed record version:

| Information | Authoritative source |
| --- | --- |
| Activity identity, objective revision, engineering stage and workflow status | Activity state and retained requirements reference |
| Active invocation and lifecycle | Active-run identity, controller ownership/lock observation, supervisor PID/start identity and terminal run evidence |
| Current clarification/human action | Explicit originating request/resolution records, not the last run's outcome |
| Prerequisites | Existing preparation, findings, environment freshness, provisioning and compatibility evaluators |
| Available next actions | Controller-defined applicability and concise effects, mapped by the UI to actual controls |
| Completed milestones and last decisions | Current artifact bindings plus recorded decisions/events, with timestamps and source references |
| Historical evidence | Immutable report/run/decision references, explicitly distinct from current readiness |

Do not use one overloaded status string to express all of these dimensions. Keep existing persisted engineering stage/status where practical; derived labels and prerequisite results do not need a parallel persistent state machine. Return machine-readable reason codes alongside concise human explanations. Distinguish unavailable, stale, failed and unknown; an empty configured-tool list is not a successful diagnostic.

The projection must not launch executables, invoke models, accept configuration or call recovery methods. Take an initial immutable state snapshot and pass it through helpers; if the version changes during related evidence reads, return a refreshed/pending result rather than combining contradictory versions. Read-only projections may observe liveness without claiming the repository is safe to inspect. Request previews still revalidate all meaningful inputs under the existing guards; a displayed readiness result grants no authority.

Use this projection for dashboard attention items, project lists, activity overview, polling and assistant context. Keep it small and explicit; a general state/event-sourcing framework is unnecessary.

### Clarification and human-action records

Extend the existing clarification mechanism, retaining `needs-clarification` and its originating engineering stage. Add bounded structured request metadata to the specialist result contract and current `clarification_request`:

- Stable request identity based on originating run, with stage and source report references.
- Request kind: Manager answer, Manager decision, or human action; optional environment/dependency subtype.
- Concise summary and instructions; required evidence/prerequisite categories drawn from existing supported operations.
- Explicit Manager response/resolution reference, timestamp and rationale. Preserve the request in its originating result and resolution history; do not overwrite its original report.

Treat specialist classification/instructions as proposals. They cannot add grants, approval authority or executable arbitrary actions. The controller validates allowed kinds, references, sizes and prerequisite mappings. A dependency request uses the fixed supported sequence; a general human action can use supplied instructions without inventing a complex configurable workflow language. Deterministic step status derives from existing evidence, with a human assertion only for work genuinely performed outside the Factory.

Keep older results without structured metadata readable and usable. For an active legacy narrative request, show the originating report and let the Manager explicitly select the appropriate request type when needed; never guess action completion from prose. Amend native candidate schemas/result validation carefully so legacy accepted artifacts remain readable, while new results retain strict field/type/size/role checks. Add the contract field only where applicable; do not mandate a large request object in every specialist response.

Reuse `respond_to_clarification` for answers and decisions, and the same underlying resolution operation for completed human actions. The UI must explain when an answer materially changes requirements/scope and direct that case to existing revision/approval routes. A generic answer cannot falsely mark declared provisioning prerequisites complete. Preserve ability to correct a misclassified request with a recorded Manager reason rather than forcing provisioning for every clarification.

Resolution and provisioning previews must bind request identity, originating run/stage, approval version, accepted snapshots and current prerequisite evidence. Revalidate under the controller/repository guards at submission. Reject duplicate, stale and cross-request submissions. Do not create two competing representations of whether a request remains active. Existing `clarification_responses`/decisions can retain resolution references; add no separate task database.

## 4. Execution correctness and recovery

### Correct the proven race

Remove `review_bypass_preview` from unguarded GET rendering. Eligibility display must use a pure predicate/read-only projection. A separate explicit preview action may perform the full guarded, repository-validating preview. Audit every web read, document picker, dashboard/status helper and CLI read path for indirect `state()` calls.

Separate state loading from explicit interruption recovery sufficiently that a getter cannot write recovery state accidentally. Existing call sites that perform recovery must own the controller guard. The UI must not acquire the execution-held guard merely to render status; it should remain responsive during a run. Reuse the current nonblocking lock and ownership assumptions; a read-only lock check, if needed, must neither mutate activity state nor interpret a busy lock as permission to recover.

Persisting running state before spawning remains necessary. An absent `process.json` in that interval means startup not yet established. Do not turn a grace-period expiry or missing progress events into proof of interruption. Once launched, preserve PID/start-tick identity checks and verified signalling. If identity cannot be read, communicate uncertainty and keep safety gates; never kill by unverified PID.

### Lifecycle presentation and transition rules

| Evidence | Display and allowed behaviour |
| --- | --- |
| Authorised controller is executing/preparing; process identity not yet published | Preparing authorised invocation. No recovery requirement or repository reconciliation |
| Matching live supervisor identity | Active invocation; show observed progress/time. Sparse events or a failed poll do not imply death. Cancellation remains an explicit request |
| Transport ended, controller still validating outputs/source and saving completion | Completing and verifying results; retain active run until terminal controller outcome is committed |
| Controller terminal outcome recorded | Completed/failed/cancelled as established, plus separate specialist outcome such as needs clarification |
| Controller ownership gone and supervisor identity verified absent/dead, running record incomplete | Interrupted candidate; offer explicit guarded verification/recovery. Inspect source only after established cleanup or the existing bound Manager stop statement |
| Controller gone but matching supervisor lives, or termination identity is uncertain | Explain active orphan/unknown termination accurately; no claim of safe repository reconciliation. Any cancellation/cleanup remains a separately explicit action |
| Repository drift with no invocation | Explain changed inputs and existing reconciliation route; do not describe an execution interruption |

Use the same lifecycle projection for page and polling. Polling should preserve current content on errors, identify stale observations with a timestamp and retry within current bounds. On terminal transition, refresh to the current activity position. Do not infer completion from an agent message or from the supervisor exiting before controller finalisation.

Recovery must still verify approval provenance, process termination, Git/repository identity, source changes and permitted failure kinds. Same-stage recovery remains restricted to eligible unchanged unsuccessful invocations. Reconciliation of unknown or changed source retains its existing explicit approval and planning consequence. Do not add a generic “resume anyway” path. Do not automatically recover or reconcile the genuine activity to demonstrate a fix.

## 5. Information architecture, project settings and overlays

| Location | Content / entry points |
| --- | --- |
| Factory Settings | Codex account/capacity, installed Codex compatibility, Factory configuration, model/reasoning defaults and specialist defaults |
| Project Settings | Repository/project configuration supported by the current controller, environment, approved resources/dependencies, project write compatibility and related project-specific settings |
| Activity | Requirements/reports, workflow, execution, findings, Manager decisions, clarifications/human actions, and contextual buttons for relevant Project Settings sections |

Add a prominent **Project settings** navigation control to the project page. Use a project-scoped settings route, for example `/projects/{project}/settings`, defined before or safely distinguished from dynamic activity routes. Preserve old `/settings?project=…` bookmarks with a read-only redirect to the project page/section; the destination must no longer frame project configuration as global Factory Settings. Keep CLI compatibility for existing settings commands unless an actual controller change requires a documented additive option.

Extract shared environment and target-compatibility form/result components from the current settings template. Render the same components in Project Settings and in activity dialogs. Keep the same server-side validation, protected POSTs, revision checks, diagnostic confirmation and explicit compatibility acceptance. Do not create separate overlay-only workflow logic.

Contextual interactions should provide:

- **Project environment**, **Run diagnostics**, **Review provisioning** and **Verify write access** buttons when relevant, with prerequisite reasons beside unavailable actions.
- A large dialog, approximately desktop content width with viewport margins, a labelled heading, a scrollable body and reachable action/cancel area. Use native dialog focus containment, Escape and focus return; confirm behaviour with keyboard and zoom.
- A validated activity return reference containing only allowed project/activity/document identifiers and local section information. Preserve selected document/revision, active request, unsaved form content on validation failure, and sensible scroll/focus when returning.
- After save/check/acceptance, refresh the deterministic current-state summary and the affected request steps while retaining activity context. An error must show the exact failed field/check and leave the Manager able to edit or cancel.
- Ordinary full-page project settings links as an accessible fallback. No arbitrary redirect URLs or additional mutation by GET.

Use separate path rows and key/path variable rows for ordinary editing. Keep exact JSON review behind technical disclosure if useful. Provide adequate width, wrapping, resizable multi-line fields and copy/select facilities for long paths. Do not introduce a filesystem browser with broader access. Allowlist variables and canonical grant validation remain in `configuration.py`.

## 6. Environment assistance and operational assistant

### Reviewable environment proposals

Use deterministic facts first: executable absent, executable outside grants, restricted startup failure, changed resource/environment revision, or changed target boundary layout. Present the relevant check and a practical next action. For the assessed OpenSSL failure, explain that npm attempted to read a denied runtime configuration; an appropriate remedy may be a Manager-prepared approved public configuration and narrow `OPENSSL_CONF` reference. Do not generalise this into granting `/etc`, reading arbitrary system configuration, or copying unknown potentially sensitive files.

For failures requiring interpretation, offer **Ask the Factory about this check**. Extend the existing assistant result with a bounded optional configuration proposal only when requested. It must include evidence, current revision, exact proposed paths/variables/tool names, reason, assumptions and expected reverification. A proposal is untrusted data. Apply the same deterministic validation to proposals as to manual entry before a reviewable diff is offered. Nonexistent or unverifiable paths require the human to prepare/identify them; never invent their existence.

The Manager can edit, decline or approve a proposal through the existing environment save approval. No AI response directly saves configuration, installs packages, grants reads, accepts compatibility, runs diagnostics or resolves the clarification. A changed proposal/revision requires a fresh review. Subsequent diagnostics remain a separate explicit local request; they are not a model turn. Tool startup is insufficient to claim package completeness or browser launch.

Recommended prerequisite policy, subject to Manager acceptance: require current passing configured diagnostics for a human-action request that depends on environment/dependency changes, and for write continuation dependent on that request. Keep diagnosis/explanation possible under the existing safe read-only gates; do not impose new environment prerequisites on unrelated questions or context-only work. Make missing/unconfigured tools explicit instead of asserting universal readiness. Do not offer an implicit diagnostic-freshness waiver through a generic clarification answer.

### Authoritative Ask the Factory context

Extend the existing operational assistant, not its authority. Include a small, versioned context envelope in the actual `candidate_prompt` projection, with its digest bound to the approved invocation:

1. The shared current-state observation, its timestamp/version and uncertainty, including engineering stage distinct from explanation invocation stage.
2. Available action identifiers, exact current UI labels, prerequisites, effects and safe contextual targets, sourced from the same application definitions as the UI.
3. Current unresolved clarification/action and linked resolution/provisioning records; recent relevant Manager decisions with provenance.
4. Current environment configuration summary, relevant diagnostic results/output excerpts and freshness; write-compatibility status with actual layout changes where known.
5. Approved requirements/plan references, relevant findings/report excerpts, selected document revision and current-versus-historical labels.
6. Relevant Factory operational documentation about the question's feature and actual navigation, plus selected prior exchanges. Preserve immutable full references and disclose omitted/truncated content.

Do not supply every report, snapshot, lockfile and execution log to every question. A small explicit context selection based on selected action/request/document and question category is sufficient; avoid a retrieval service or autonomous exploration system. Use a bounded common state envelope plus relevant evidence excerpts. Include full selected documents only when appropriate and within existing prompt limits. If the evidence is insufficient, the assistant must state that rather than infer an unrecorded decision. Retain the exact selected context/digests in the existing request evidence.

The assistant should answer with a concise direct conclusion, the next few steps and consequences when relevant, and supporting references. It must distinguish human-reported provisioning, successful version checks, successful implementation validation, and historical assumptions. It must not invent controls or claim readiness from a historical plan review.

A response may reference known action IDs; the server validates them and renders existing buttons or contextual entry points only if currently applicable. Unknown/stale references become plain explanatory text with a refreshed-state notice. Recheck applicability when clicked, and keep every state-changing action behind its existing preview/approval. Do not turn AI text or returned command strings into executable controls.

### Deterministic help and explanation review

Routine “What stage am I at?”, “What do I do next?”, “Where are Project Settings?”, “Is it running?” and “What does this approval do?” should use current controller explanations and actual controls without a model invocation. AI remains useful for interpreting diagnostics, explaining engineering rationale and discussing decisions.

While execution/reconciliation gates prohibit Ask, present those deterministic answers and relevant read-only history. Do not create concurrent invocations, expand source access or waive recovery restrictions. Factory operational documentation should be selected controller-supplied context, not a new filesystem read grant to the assistant.

On an explanation's completion, open its retained answer in the existing document viewer with the original question, timestamp, source document and context observation. Present the full answer only once. **Ask a follow-up** binds that exchange and its relevant prior context even after another engineering invocation. **Return to current activity** restores the current overview/default document. All questions/answers/revisions remain navigable. Explanations do not appear in Manager direction; adoption into direction requires the existing explicit Manager action and has its normal consequences.

## 7. Application-wide presentation requirements

Apply the following to dashboard, project, activity, explanation, review, approval, commissioning, configuration, Git preparation/delivery, documentation and operational-guidance screens as relevant:

| Area | Required behaviour |
| --- | --- |
| Decisions | Start with action, reason, authority/effect, outstanding prerequisites and concise changed-file/evidence summary |
| Important actions | Identifiable primary/secondary buttons with concise verbs; reserve ordinary links for navigation/references. Navigation to a major workflow interaction may use the established button-styled link semantics |
| Technical evidence | Collapsed by default, selectively opened in the existing viewer; no raw snapshots/results under “questions” |
| Reports and diffs | Select document/file and revision, bounded scrolling/pagination, clear displayed-versus-retained limits; preserve access to full audit evidence |
| Approval forms | Reachable before optional long evidence; a suitable persistent action area within the decision panel/overlay, without obscuring text or bypassing review. Bind the same exact evidence regardless of display limits |
| Inputs | Adequately sized/resizable textareas for rationale/direction and structured paths/variables; readable labels, field-specific errors and retained edits |
| Feedback | Confirm completed effect, what remains and next action; do not imply a save launched verification or authorised a specialist |
| Current/history | Mark historical reports and outcomes, their snapshots and later resolving decisions. Preserve original wording and revisions |
| Navigation | Consistent cancel/return, keyboard focus restoration, safe local targets and preservation of activity context |
| Accessibility | Keyboard operation, visible focus, labels/status text independent of colour, usable zoom/narrow layout, no essential action hidden in an overflowing panel |
| Visual identity | Reuse existing Nexus assets, dark surfaces and purple/blue semantic accents; no branding replacement |

Reuse existing bounded Markdown and diff areas. Fix multiple-open-panel composition rather than layering more height rules on it. Load large run evidence when requested through validated allowlisted artifact identifiers; do not eagerly parse/render every historical result into an activity page. Keep exact evidence immutable and inspectable, with bounded output or a safe full export path for an individual permitted artifact. Avoid an unrestricted file-serving endpoint or a new document system.

## 8. Ordered implementation work packages

| Package | Scope and principal modules/files | Completion evidence |
| --- | --- | --- |
| WP1 — Execution observation and recovery | `workflow.py` state/progress/recovery functions; `web.py` activity eligibility/polling; `execution.py` only if launch/identity handling needs correction; targeted `test_execution.py`/UI coverage | Reproduce and eliminate the GET/startup mutation; healthy, orphaned, dead, unknown, finalising and terminal cases retain safe recovery behaviour |
| WP2 — Current activity and actions | Shared read-only controller projection in `workflow.py`, formatting in `presentation.py`; `web.py`, `cli.py`, dashboard/project/activity templates and `factory.js` | Consistent objective/stage/readiness/request/next action across views; historical outcomes annotated and routine guidance deterministic |
| WP3 — Clarification and provisioning lifecycle | `workflow.py` result completion/response/provisioning/resolution; bounded schema/prompt changes in `backends.py`; relevant CLI operations; `manager_controls.html` and approval/activity components | One disposable end-to-end provisioning case, one simple answer/decision variant and meaningful negative cases; explicit resolution, retained work and separate execution approval |
| WP4 — Project configuration in context | `web.py` project settings routes/context returns; extracted project environment/write-compatibility template components, `project.html`, `settings.html`, activity dialogs, `factory.js`/CSS; existing configuration/compatibility services reused | Project/global separation, direct activity access, refresh/diagnose/accept without lost context; validation errors and keyboard return work |
| WP5 — Evidence and UI consistency | `activity.html`, `manager_controls.html`, `preview.html`, shared macros and remaining templates; `factory.css`/JS; bounded allowlisted evidence read handlers | Large-report/lockfile scenario remains inspectable with reachable actions; consistent controls, readable forms and current/history distinction across the application |
| WP6 — Operational assistance and integrated acceptance | `workflow.py` context selection; `backends.py` actual prompt projection and validated action/proposal references; `agents/operational-assistant.md` if needed; curated `docs/ui-onboarding.md`/`docs/onboarding.md`; integrated fixture/browser validation | Representative questions grounded in exact current state and actual controls; retained follow-up; environment proposals validated and approved; preservation and security scenarios pass |

Dependencies: WP2 builds on WP1's execution semantics; WP3 uses WP2; WP4 can reuse existing services while integrating WP3 actions; WP5 applies the shared presentation patterns; WP6 depends on the final action and context contracts. Avoid temporary duplicate implementations when packages overlap. Update maintained onboarding as the final interactions settle rather than producing a separate manual for each package.

No changes to target repositories form part of these packages. Avoid changes to hashed engineering workflows/policies/templates unless essential; the operational assistant instruction file is already a separately included engineering-explanation input. New request guidance can use the existing bounded response-contract construction where appropriate. Any actual process-definition change must satisfy Section 9 rather than triggering an unnoticed replan.

## 9. State compatibility, update and preservation

Preservation is an acceptance gate, not a later migration clean-up task:

1. Additive readers must accept existing activity/profile versions, narrative-only clarification results, historical answers, absent optional fields and previously resolved provisioning. Keep original IDs, run order, report bytes, requirements, findings, plan bindings, scope, protected/adopted work, preparation, validation choices and decisions.
2. Recognise explicit recorded responses or old provisioning decisions as legacy resolution. Annotate that provenance in derived presentation. Do not change the actual real activity during development or reopen it merely because new resolution metadata is absent.
3. Use disposable representative copies or synthetic records for compatibility verification. Redirect all copied target references to a marked disposable target before exercising any operation; do not operate a copied profile that still points to the genuine repository. Prefer minimal synthetic records when full private evidence is unnecessary.
4. Do not rewrite historical reports, fabricate passed diagnostics, relabel old acceptance as approval of new authority, or overwrite `process_hash`/compatibility digests to bypass checks. Invalidate outstanding invocation previews when their meaningful inputs change.
5. The currently assessed engineering process definitions can remain byte-stable for UI/controller work. If an essential definition change would invalidate the reviewed baseline, assess it explicitly. A narrow, reviewable Manager acceptance of compatible process changes may be needed to retain the stage; do not implement a general baseline-waiver feature or silently reset the plan. Material engineering/security changes retain normal reassessment requirements.
6. Native transport/configuration/assessor changes intentionally invalidate compatibility (`contract_digest`). Require owner-requested verification and acceptance of the updated installed contract, then target write compatibility where required. This is environment/security reverification, not a reason to repeat completed project engineering.
7. Preserve the real revision-3-versus-revision-2 diagnostic discrepancy. When the application is updated, show the remaining fresh-diagnostics requirement accurately. A future authorised Manager diagnostic can resolve it; this plan grants no such operation on the real project.
8. Loading future application changes may require the owner to restart the Factory after active invocations stop. Development must not stop/restart it. Give the owner concrete update/reverification instructions after implementation; no automatic recovery on startup or page load.

The paused Beyond the Interface activity must remain at implementation, with the reviewed plan and its preparatory work retained. A fresh eventual invocation should be told which preparation and human provisioning are already complete and what implementation/verification remains. A changed boundary may legitimately require fresh compatibility; it must not recreate requirements, redo planning, discard files or rerun already completed provisioning as an engineering stage.

## 10. Proportionate automated verification

Use `python -m pytest` and existing disposable/fake execution fixtures. Extend maintained tests where the changed behaviour belongs; do not build a second runner or duplicate controller coverage in every template test. The existing assessment run covered 107 selected checks across sandbox/restricted reruns; that is baseline evidence, not proof of proposed changes.

Meaningful additions/adjustments:

- Deterministic interleaving regression for an activity GET whose initial state precedes native running-state publication, before and after PID identity publication, while the execution guard is held. Assert no state/evidence mutation, no false interruption and accurate later completion. Cover explanation as well as implementation without duplicating transport tests.
- Execution lifecycle cases for matching live identity, startup absence, controller death, PID reuse/unreadable identity, completion validation, canceled/timeout cleanup and genuine interrupted recovery. Retain existing descendant termination and unchanged-source recovery tests.
- One integrated disposable human-action scenario: manifests created and work retained; dependency fixture provisioned; environment revision/diagnostics refreshed; exact provisioning accepted; changed layout verified/accepted; request explicitly resolved; separate continuation approved. Fake native diagnostics/transport are labelled fixtures, never claimed as new installed native acceptance.
- Focused rejection cases: stale/cross-request approval, duplicate acceptance/resolution, unresolved prerequisites, out-of-scope provisioning, protected/Git changes, invalid grant/variable, unknown action reference, forged proposal and wrong evidence digest. Reuse existing security tests for unchanged invariants.
- Legacy read/preservation cases, including a resolved old provisioning record with a historical needs-clarification run and a later Ask exchange. Assert correct current display and unchanged original report bytes/plan/stage.
- Actual assistant prompt assertions: current engineering stage, unresolved request, diagnostic freshness/results, real action identifiers/consequences, context time and selected history reach the prompt. Irrelevant huge logs/lockfile content does not. Validate unknown/stale links and proposal edits deterministically.
- A small set of UI integration assertions for shared project components, context return and evidence selection. Retain Host/Origin/CSRF, safe Markdown, allowlisted paths, bound approvals and no GET mutation checks. Scope browser tests to behaviour that requires a browser.

Run the relevant focused checks while implementing, then the maintained full suite once for the integrated deliverable, with actual skips/failures and environmental restrictions recorded. Escalated namespace checks, if necessary, require the usual permission. Passing fixtures cannot substitute for separately authorised installed native compatibility or human usability acceptance.

## 11. Practical acceptance scenarios

Use disposable projects throughout development and walkthroughs. The Manager should undertake the browser journey using on-screen instructions and Ask the Factory, without an external assistant providing the sequence. Record whether each result was observed, failed or not exercised; do not claim independent usability from code assertions alone.

| Scenario | Demonstration and acceptance observation | Packages |
| --- | --- | --- |
| 1. Healthy execution | Launch a fake specialist with a deliberate startup interval and visible progress; reload/open another tab. It stays starting/running/finalising and never requires recovery | WP1 |
| 2. Genuine interruption | Stop only the authorised disposable fake controller/process; distinguish surviving supervisor, unknown cleanup and established termination. Recovery/reconciliation remain gated and accurate | WP1 |
| 3. Current position | At planning, provisioning and implementation-approval positions, Manager can identify objective, completed work, outstanding work, next action and its consequence from the activity | WP2 |
| 4. Dependency request | Fake implementer creates manifests then requests provisioning. UI identifies a human action and presents instructions and prerequisites, with no competing generic answer route suggesting the installation is complete | WP3 |
| 5. In-activity environment | Open large project environment overlay, edit approved resource rows, save, run selected restricted fixture diagnostics, correct an error and return to the same activity/document/focus context | WP4 |
| 6. Provisioning preserves work | Review exact disposable lockfile changes and accept them. Preparatory source, reviewed plan, findings, requirements and prior reports survive byte-for-byte where unchanged | WP3 |
| 7. Write renewal explained | Add fixture `node_modules`; show why prior absent-path acceptance is stale. Verify and accept the current replica layout within activity context, without authorising implementation | WP2/WP4 |
| 8. Explicit resolution | Accept provisioning while another prerequisite remains: request stays visible. Complete it and explicitly resolve once. Also exercise eligible combined acceptance/resolution; no redundant provisioning approval | WP3 |
| 9. Historical outcome | After resolution, implementation is clearly awaiting its next approval. Historical needs-clarification and old explanation remain accessible and annotated, without active blocker styling | WP2/WP5 |
| 10. Large evidence | Use a representative multi-thousand-line lockfile, large report, snapshot and diff. Inspect selected files/revisions without uncontrolled expansion or losing decision/cancel controls | WP5 |
| 11. Settings separation | Global Settings contains only global matters; Project Settings is prominent and contains environment/write access. Old project-settings links safely arrive at the new location | WP4 |
| 12. Consistent controls | Review dashboard, project, activity, approval, settings, documentation and guidance at laptop/desktop, narrow width and 200% zoom. Main actions are identifiable; keyboard focus/cancel/input sizing work | WP5 |
| 13. Ask accuracy | Exercise the representative operational/engineering questions below against changing fixture states. Answers cite current evidence, distinguish historical claims and point only to available implemented controls | WP6 |
| 14. Follow-up | Ask about a selected report, ask a follow-up after returning later, inspect earlier revisions, then return to current activity. One full answer surface; questions and provenance retained; no conversion into Manager direction | WP5/WP6 |
| 15. Authority | Decline each approval; nothing executes or changes. Test stale preview, unsafe resource proposal, invented action ID and source prompt injection. All existing restrictions remain effective | All |
| 16. Record survival | Open representative pre-update records with omitted optional fields; compare retained IDs, reports, decisions, findings and plan bindings before/after authorised fixture operations | WP2/WP3/WP6 |
| 17. Existing-stage continuation | Use a disposable equivalent of the Beyond the Interface paused state, including legacy resolution and stale diagnostics. Complete only current prerequisites, separately approve continuation and continue implementation without repeating planning/preparation/provisioning | WP3/WP6 |

For scenario 13, cover these question groups and required grounding:

| Questions | Required evidence / answer quality |
| --- | --- |
| What are we delivering, what is complete, what remains, can implementation continue? | Current objective/stage, approved plan, latest report, completed human inputs, remaining prerequisites; “ready for approval” does not mean verified implementation |
| Why clarification, why dependencies, what exactly must I do, which action first? | Originating request and instructions, action-specific ordered sequence, current evidence of each completed prerequisite |
| Where configure environment, why refresh diagnostics? | Actual contextual Project environment control, revision/identity change and last diagnostic evidence |
| Why write compatibility invalid, how verify/accept? | Concrete boundary-layout difference and actual verification/acceptance controls; explain their limited authority |
| Has it resolved, why historical needs clarification? | Explicit or provenance-labelled legacy resolution and immutable run history; no inference from the last run alone |
| Is execution active or interrupted? | Deterministic current lifecycle observation with time/uncertainty; no additional specialist while a run is active |
| Why this engineering decision? | Approved plan/report section and relevant Manager decision, clearly identifying missing rationale rather than inventing it |
| How use this feature, what does approval do? | Implemented feature documentation/action catalogue, exact effect, prerequisites and retained separate authorities |

Scenario 17 on the genuine activity is a **future owner-authorised operational acceptance**, following the disposable demonstration and updated native compatibility acceptance. This implementation plan neither authorises it nor uses the real activity as a test fixture. Stop at a reviewable continuation preview until the Manager separately authorises execution.

## 12. Decisions, exclusions and completion boundary

Implementation authorisation should confirm the assessment's four remaining decisions: conditional combined provisioning/resolution; current-diagnostic requirements for dependent human actions/write continuation; provenance-based handling of legacy resolved requests; and explicit treatment of any unavoidable process-definition incompatibility. The recommended defaults above avoid redundant decisions while preserving authority. The agreed settings architecture and explicit specialist approval need no further discovery exercise.

Excluded: application implementation during this assessment; real activity/target mutation for testing; live deployment, push, PRs, external commands/services, credential copying/new authentication, package installation, automatic grants, unrestricted environment inheritance, new specialists, concurrent assistant invocations, automatic stage progression, generic chat/task engines, unrelated architecture refactoring and a broad visual redesign.

No material architectural replacement is proposed. The narrowly scoped additions are a read-only state/action projection, structured request metadata, shared project configuration components, and a bounded assistant context/proposal contract. They address demonstrated gaps in existing mechanisms. If implementation reveals a requirement for broader persistent state, a new orchestration subsystem or changing reviewed engineering authority, explain why these existing mechanisms cannot support it and return for a concrete Manager decision before expanding scope.

Completion requires the integrated maintained checks, practical browser acceptance record, preservation evidence and an honest list of remaining native/operational limitations. Provide owner loading/reverification instructions without operating the existing Factory processes. Any real continuation remains a fresh exact invocation approval at the existing engineering stage. This document grants no implementation or operational authority.
