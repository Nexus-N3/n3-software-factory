# Manager workflow, UI and operational assistance — consolidated assessment

| Field | Value |
| --- | --- |
| Date | 18 December 2026 |
| Status | Assessment complete; proposed corrections require separate Manager authorisation |
| Scope | EX-01, ENV-02, UX-03–UX-07 and AF-01 |
| Evidence activity | `beyond-the-interface` / `publication-platform-foundation` |
| Companion | [Consolidated implementation plan](2026-12-18-manager-workflow-ui-operational-assistance-implementation-plan.md) |

## 1. Executive summary

The Factory has most of the required execution, approval, resource configuration, document retention and provisioning mechanisms. Its Manager journey does not connect them reliably. Controller state, historical specialist outcomes, provider prerequisites and technical assurance evidence compete for attention. The Manager must reconstruct the intended sequence and interpret internal details to use capabilities that already exist.

The assessment confirms a controller defect capable of producing EX-01. Activity rendering calls a state-mutating review preview without the controller lock. A concurrent authorised invocation can publish its running state before its supervisor identity file exists. The GET then treats that startup window as interruption and writes recovery state. Later identity publication produces the contradictory instruction to stop the active supervisor. A disposable interleaving reproduced both messages. This is a root-cause correction, not a proposal to conceal recovery warnings. The two genuine runs completed normally; preserved records cannot establish their precise browser-request timing.

UX-06 also includes a controller issue: provisioning acceptance silently consumes the outstanding clarification. Its existing approval can support explicit resolution, but currently neither its label nor its prerequisites communicate that consequence. Other major defects arise in presentation and context assembly: full reports and raw evidence are presented as questions; project settings reside under global Settings; historical outcomes remain prominent after resolution; and Ask the Factory lacks authoritative current workflow and navigation information.

An additional material discrepancy emerged. The genuine profile is environment revision 3, but its diagnostic reference identifies a passing revision-2 assessment. The refreshed configuration is recorded, and write compatibility was subsequently accepted for the new `node_modules` layout. Fresh restricted diagnostics after the revision-3 refresh are not corroborated by the available records. Existing invocation readiness does not enforce diagnostic freshness, so “ready for approval” must not be interpreted as “all environment verification complete.” No diagnostic or recovery was run on this genuine project during the assessment.

The recommended implementation is six coherent packages within the present Python/FastAPI/Jinja/vanilla-JavaScript application: execution correctness, shared current-state reporting, actionable clarification/provisioning, project settings with contextual overlays, evidence and interaction consistency, and operational assistance. No new specialist role, chat service, workflow engine or infrastructure is justified.

## 2. Scope, method and evidence confidence

Read the governing repository instructions, requirements v0.6, implementation plan, root policies, architecture and relevant onboarding/review material as product context. Historical delivery restrictions describe earlier stages of the product; the present commission governs this assessment. Internal Factory role files were examined as application content.

Inspection covered the controller, provider prompt/schema, execution supervisor, resource validators, compatibility and diagnostic code, CLI, all UI template types, stylesheet/JavaScript, maintained tests and selected private records. Real records were read directly as JSON/Markdown. No Factory operation was invoked against the genuine activity or target. No credentials were opened, copied or used for authentication. No real specialist invocation, package installation, operational recovery, existing-process operation, deployment or Git delivery occurred.

Evidence terms used below:

| Term | Meaning |
| --- | --- |
| Confirmed | Direct source/record evidence or a disposable reproduction establishes the behaviour |
| Proposed | A correction or interaction design to be implemented after authorisation |
| Unverified | Manager observation is credible, but the inspected evidence cannot independently establish its exact occurrence or cause |

### Source reference index

Line numbers describe the inspected source baseline; symbols remain the primary references.

| Ref | Source and significance |
| --- | --- |
| S1 | [workflow.py:322](../../../src/engineering_harness/workflow.py#L322), `state`, `save`: state reading also performs interruption recovery and writes approval versions/events |
| S2 | [web.py:575](../../../src/engineering_harness/web.py#L575), `activity_view`: independent state/evidence reads, default selection, review eligibility probe; [workflow.py:703](../../../src/engineering_harness/workflow.py#L703), `review_bypass_preview`, calls `state` |
| S3 | [execution.py:92](../../../src/engineering_harness/execution.py#L92), `process_identity`, `same_process`, `terminate_supervisor`; [execution.py:342](../../../src/engineering_harness/execution.py#L342), `supervise`: launch, identity publication, deadline and cleanup |
| S4 | [workflow.py:1088](../../../src/engineering_harness/workflow.py#L1088), `_next`: durable running state before backend execution; completion saves a copy of the pre-execution controller state |
| S5 | [workflow.py:1312](../../../src/engineering_harness/workflow.py#L1312), `progress`, `recovery_readiness`, `_reconciliation_execution`, `response_recovery_preview`: lifecycle projection and recovery constraints |
| S6 | [workflow.py:258](../../../src/engineering_harness/workflow.py#L258), provisioning preview/confirmation; [workflow.py:631](../../../src/engineering_harness/workflow.py#L631), clarification response; [workflow.py:1652](../../../src/engineering_harness/workflow.py#L1652), `_complete` |
| S7 | [configuration.py:138](../../../src/engineering_harness/configuration.py#L138), resource variables, environment/dependency/path validation, identities; [workflow.py:208](../../../src/engineering_harness/workflow.py#L208), environment save and revision evidence |
| S8 | [compatibility.py:520](../../../src/engineering_harness/compatibility.py#L520), target layout/write acceptance; [compatibility.py:604](../../../src/engineering_harness/compatibility.py#L604), environment freshness and restricted diagnostics |
| S9 | [web.py:134](../../../src/engineering_harness/web.py#L134), activity/stage presentation; [activity.html:1](../../../src/engineering_harness/ui/templates/activity.html#L1), actions, explanation, document viewer and evidence hierarchy |
| S10 | [manager_controls.html:1](../../../src/engineering_harness/ui/templates/manager_controls.html#L1), generic clarification form and open report sections; [preview.html:1](../../../src/engineering_harness/ui/templates/preview.html#L1), assurance and approval placement |
| S11 | [settings.html:1](../../../src/engineering_harness/ui/templates/settings.html#L1), mixed Factory/project configuration; [project.html:1](../../../src/engineering_harness/ui/templates/project.html#L1), concealed settings access; [web.py:717](../../../src/engineering_harness/web.py#L717), settings handlers/redirects |
| S12 | [workflow.py:557](../../../src/engineering_harness/workflow.py#L557), question/revision and last-four-exchange context; [workflow.py:748](../../../src/engineering_harness/workflow.py#L748), `_request`; [backends.py:263](../../../src/engineering_harness/backends.py#L263), actual prompt projection |
| S13 | [operational-assistant.md](../../../agents/operational-assistant.md), guidance and engineering-explanation obligations; [factory.js](../../../src/engineering_harness/ui/static/factory.js), polling, forms and dialogs; [factory.css](../../../src/engineering_harness/ui/static/factory.css), bounded document areas, form sizes, shared Nexus palette |
| S14 | [process.py:70](../../../src/engineering_harness/process.py#L70), `load_process`; [compatibility.py:26](../../../src/engineering_harness/compatibility.py#L26), `contract_digest`: process and installed-boundary acceptance invalidation |

### Local record references

Private evidence was inspected in place; it is not copied into the repository. All times below are UTC. Let `W` mean `/home/mike/.local/share/n3-engineering-harness`, `P` mean `W/projects/beyond-the-interface`, and `A` mean `P/activities/publication-platform-foundation`.

| Ref | Record |
| --- | --- |
| R1 | `A/state.json`: requirements revision 1, stage `implementation`, status `awaiting`, approval version 14, `plan_reviewed=true`, no active run or clarification request |
| R2 | `A/evidence/runs/pending-{1,3,9,11}/{request,outcome,result,execution}.json`, retained transport progress/process identities and associated `A/reports/` documents |
| R3 | `P/project.json`; `P/evidence/development-environment/{9d7b3697ad964621bc2f4e49510abb3c,2434951c8b884b109c996ca541bcaff4,3c8ba5340d21440192965e9cb7daccff}.json` |
| R4 | `P/evidence/environment-diagnostics/{89e03db59a7441989cefd0c5ea6a5b66,cb63145e74f0469c962447e3b96720d9}/assessment.json` |
| R5 | `A/evidence/provisioning-2b89a81b1cda4cb2aaf3ae36c676c8b0.json`; `W/codex-compatibility.json` and target assessment `W/evidence/codex-compatibility/5201a84b60f94df89b9cdc1a07b8312c/assessment.json` |

## 3. Existing architecture and reusable capabilities

The CLI and loopback web adapter share `Harness`. JSON activity records are authoritative; Markdown reports, immutable report references, decisions, events and run evidence retain the engineering history. The three fixed workflows remain engineering, documentation and operational guidance. Engineering explanations reuse the operational assistant through a separately approved read-only clarification invocation that restores the prior engineering status/stage.

Native execution already records exact invocation approvals, process identities containing PID and Linux start ticks, structured lifecycle/engineering/transport outcomes, bounded progress and descendant cleanup. Recovery checks distinguish known cleanup from unknown termination, bind explicit stop statements, and require reconciliation or tightly constrained unchanged-stage recovery. These safeguards should be retained.

Environment configuration already supports explicit executable search directories, canonical external dependency grants, an allowlist of resource-location variables including `OPENSSL_CONF`, configured `--version` diagnostics and exact provisioning paths. The controlled shell inherits no unrestricted host environment. Project environment revisions and identities make earlier evidence stale. Write compatibility assesses a disposable replica of boundary path types, including absent/present `node_modules`; acceptance is separate from specialist authority.

The UI already has a document viewer, revision selection, document comparison, paginated Markdown, bounded reading areas, technical disclosure sections, dialogs, primary/secondary button styles, focus styling, protected forms and one-use previews. The problem is inconsistent composition and interpretation of those pieces. No replacement frontend is needed.

## 4. Corroborated engineering sequence and current position

| UTC on 18 December | Established evidence |
| --- | --- |
| 09:35–09:39 | Requirements sealed; planner completed (`pending-1`) |
| 09:56–09:58 | Independent plan review ready (`pending-3`); activity reached implementation |
| 09:58 onward | Local Git preparation and project write assessments/acceptances recorded |
| 12:31 | Environment revision 1: configured Node runtime; node passed, npm/npx failed reading `/etc/ssl/openssl.cnf` inside the restricted boundary |
| 12:37 | Revision 2 approved a narrow public OpenSSL resource and `OPENSSL_CONF`; node/npm/npx restricted startup passed |
| 12:38 | Project write acceptance recorded for layout with `node_modules` absent |
| 12:41–12:43 | Manager selected reviewed validation responsibilities and directed manifest preparation, followed by human provisioning |
| 12:47–12:48 | Ask the Factory explanation (`pending-9`) completed normally, retaining implementation stage |
| 12:58–12:59 | Implementer (`pending-11`) created `package.json`, `.node-version`, ignore-rule changes; returned `needs-clarification` with precise `npm install` instructions; transport/controller completed normally |
| 13:11 | Environment revision 3 recorded Manager-reported dependency installation and refresh |
| 13:14 | Provisioning acceptance recorded the generated lockfile, retained stage/plan/work and removed the active clarification |
| 13:15 | Target write assessment passed and was accepted for layout with `node_modules` now a directory |

Installation itself is human-reported and supported by provisioning/snapshot evidence; this assessment did not rerun npm or verify application packages. Requirements, reviewed plan, findings and preparatory implementation remain recorded. Application implementation, its automated verification, independent implementation review and human browser acceptance remain outstanding. Continuation has not been authorised by this commission.

The current diagnostic reference still points to the 12:37 revision-2 assessment. No revision-3 assessment was found in the project's diagnostic directory. This qualifies the commissioned narrative of repeated diagnostics after refresh. The records support a return to the existing invocation-approval state, rather than proof of current diagnostic freshness or a completed application.

## 5. Assessment of commissioned findings

### EX-01 — false interruption and recovery status — High, confirmed defect

**Observed versus intended.** Both cited real invocations have terminal controller `completed` and transport `transport-completed` records (R2). One engineering outcome is `needs-clarification`, which is not an execution interruption. Preserved records do not show a durable interruption event for these runs. The Manager's temporary warnings cannot be reconstructed from a retained browser trace.

**Confirmed root-cause chain (S1–S5).**

1. `_next` saves `running`/`active_run` before `backend.run`; supervisor PID/start identity is written later by `supervise` after launch.
2. `activity_view` reads an initial atomic state snapshot through `raw`, does other work, then, if that earlier snapshot was `awaiting`, calls `h.review_bypass_preview` without `h.guard()`.
3. That preview calls `state` before checking stage eligibility. `state` assumes its caller owns the execution-excluding controller lock. If it sees `running` and no identity file yet, it writes interruption/reconciliation state and unknown termination evidence.
4. Once the supervisor identity is published, `_reconciliation_execution` correctly detects an active process but explains it in the recovery context: “Supervisor remains active; stop it before repository reconciliation.” The UI now presents recovery for a healthy invocation.
5. `progress` primarily trusts stored running status. It does not repair this contradiction. On completion, `_next` saves a copy of its earlier state, so intervening erroneous recovery writes/events can disappear. Normal completion and absence of retained interruption events do not exclude this race.

**Disposable confirmation.** With the actual activity endpoint and controller, a temporary fixture interposed native startup state immediately after the GET's initial read and before the review eligibility probe. The controller guard remained held. No supervisor or Codex was launched. The GET nevertheless wrote `blocked`, `reconciliation_required=true`, and the exact interrupted-native-run message. Publishing the probe process's own identity afterward made `recovery_readiness` produce the exact active-supervisor warning. This establishes the defective path; it does not prove the timing of each historical incident.

**Other execution gaps.** Missing/unreadable identity is not proof of death; PID start-time checking is already sound protection against recycled PIDs and should remain. Server-local `busy()` cannot represent another CLI/server worker. Conversely, stale stored `running` remains “running” in read-only progress without a liveness distinction. Polls and the page read multiple record versions independently. The correction must unify observation and make explicit recovery the only mutating reconciliation path, while retaining cleanup/unknown-state gates. Increasing a timeout or hiding warnings would not fix this defect.

### ENV-02 — assisted environment preparation — High, existing controls; assistance missing

R3/R4 establish the precise OpenSSL failure and successful narrow remedy. A host-visible Node installation did not make npm usable inside the approved boundary. The validators, resource-location variables, environment revision evidence and restricted diagnostics needed for the eventual remedy already exist (S7/S8).

The Manager currently has to infer path/grant relationships, edit JSON variables, know which tool checks to select, and interpret raw output. No diagnostic-to-remediation proposal connects those facts. The assistant request includes configuration/resource identities, but actual `candidate_prompt` omits `environment_diagnostic`; neither the current assessment results nor their output is delivered as an authoritative diagnostic summary (S12). That is a context defect, in addition to the UI issue.

Propose deterministic explanations for established conditions (missing executable, grant missing, evidence stale) and optional approved assistant interpretation for ambiguous failures. A proposal should identify the exact resource, evidence, minimal grant/variable change, alternatives and remaining uncertainty. Existing validators must reject unsafe proposals before any approval can take effect. Public resource creation/copying and package installation remain human actions; no automatic grant, install or host-variable inheritance is justified. Version checks establish startup, not dependency completeness or browser operability.

### UX-03 — continuity and current state — High, confirmed presentation defects

`workflow_progress` derives each stage caption from the last run outcome regardless of later clarification/provisioning decisions (S9). Consequently the real implementation stage still says “Last run: needs clarification” while status is `awaiting` and no clarification request remains. The historical fact is correct, its prominence and lack of resolution annotation are misleading. `s.message` is one stored message, not a coherent explanation of objective, achieved work, prerequisites and next consequences.

The current default selector prefers a primary report from the last non-explanation run. For R1 this points to the implementation report, not automatically to the old explanation. An explicit `?report=` can still select the historical explanation, and the UI has no adequate current-state warning for it. The exact stale selection in the Manager's session is unverified; the context problem is confirmed. Do not rewrite old documents to make them current. Provide a deterministic current-position summary and annotate historical evidence with its source run, timestamp and later relevant decisions.

### UX-04 — explanation presentation/follow-up — Medium, partly confirmed

Questions, answers, exact document revisions and previous exchanges are already retained (S12). The template renders a full “Latest explanation” above the workspace when the latest run is an explanation, while that answer is also available in the document viewer (S9). This confirms duplicate full-text presentation. A follow-up button exists there, but depends on the explanation being the last run. The ordinary Ask dialog also binds the currently selected document, which may be incidental to an operational question.

Current `_next` stores answers in `clarifications`, not `direction`; R1's direction entries are Manager context and a provisioning response. Full explanation insertion into Additional direction is not corroborated by the present source/records. Preserve the Manager's observation as a historical usability concern, not a confirmed current storage defect.

Use the existing viewer as the single answer surface, display the original question alongside it, offer follow-up for any selected exchange, and provide “Return to current activity.” Label guidance as explanatory and require an independent explicit Manager action to adopt any recommendation as direction. No separate chat subsystem is required.

### UX-05 — evidence volume and content — High, browser-confirmed composition defect

`activity_view` builds `questions` by matching every document path to the originating run after execution evidence has been appended to the document collection. `manager_controls` then displays every match as an open “Outstanding questions” section (S2/S10). This promotes both reports and raw run evidence into the main response flow.

The rendered disposable clarification page opened six sections: Implementation report, Inspect it, Try it, `outcome.json`, `repository-after.json`, and `result.json`. At Chrome's reported 1440 × 857 content viewport, the response form began at y≈3518 and the document viewer at y≈4396; page height was ≈5532 pixels. The screenshot confirms that the first screen is dominated by expanded report content. These measurements describe this synthetic fixture, not the exact real project's dimensions.

Existing `document-reading` limits each report to 65vh, `pre` has a height bound, document rendering is paginated, and many exact approval inputs are collapsed. Thus the absence of all size bounds is not the defect. Multiple large open panels, duplicated content and primary controls below them defeat those protections. Provisioning already collapses the diff/contents, but expanding it produces many individually bounded blocks and full exact JSON remains in the DOM. `invocation_history` eagerly reads large evidence for every completed run even when disclosures are closed; progressive disclosure currently saves visual space rather than initial loading cost.

Reuse bounded viewers and per-file selection, put concise decisions and controls first, collapse technical evidence by default, and load large evidence on explicit inspection. Keep full retained evidence accessible with honest display limits. Rationale/path fields and several dialog textareas are too small for typical content; the current 680px dialog width and three-row environment editors are source-confirmed limitations, with future keyboard/zoom acceptance required.

### UX-06 — actionable clarification and human action — Critical, confirmed controller/UI mismatch

The result contract conveys `needs-clarification` with narrative reports, not a typed actionable request (S6/S12). The UI therefore offers generic answers, while provisioning lives in a separate collapsed activity section. Neither presents a connected prerequisite sequence. Generic `respond_to_clarification` can return the stage to `awaiting` without structured completion evidence; it does not itself authorise execution or defeat write checks, but can falsely imply that an action request is resolved.

`confirm_provisioning` checks exact changed paths, reviewed scope, protected work, repository identity/Git stability, process baseline and stale approval digest. It preserves plan, artifacts, stage and findings. Those are valuable existing controls. However, it does not require current passing environment diagnostics or renewed write acceptance, and automatically pops `clarification_request`, appends the approval reason as a clarification response and sets `awaiting`. R1/R5 establish that this happened. Its displayed effect does not disclose explicit clarification resolution.

Propose a small structured clarification record: question, decision or human action, with optional environment/dependency subtype, originating run/stage, instructions and relevant prerequisite references. Preserve the engineering stage; derive task progress from existing approvals/evidence. Provisioning acceptance may explicitly resolve the linked request in the same decision when all required prerequisites are met and the Manager positively chooses that effect. If write renewal or verification remains, retain the identifiable request and resolve it afterward without asking for provisioning acceptance again. No additional universal approval stage is needed.

### UX-07 — settings, overlays and UI consistency — High, confirmed architecture/presentation issue

The current `/settings?project=…` route/template mixes account/global compatibility/defaults with project development resources and target write compatibility (S11). Project access is an inline link inside a collapsed “Repository and write compatibility” section. Activity controls repeatedly navigate away to the same global page; post-save/diagnostic redirects retain the settings page, losing the activity return context. Important actions use inconsistent links/buttons and lengthy labels. Structured path and variable editing is absent.

The agreed three-level information architecture can be delivered by reusing existing handlers and extracting project-specific template components. Factory Settings should contain global account, installed compatibility and defaults; Project Settings should contain repository/resource/target verification configuration; activities should host engineering work and contextual access to those same components. Large accessible dialogs should retain the activity/document/scroll context and show action feedback with refreshed prerequisites. No frontend framework or generic modal platform is necessary.

Application-wide review also found the same small rationale inputs, technical field labels and diffuse decision information in findings, review bypass, Git delivery, configuration and commissioning flows. Dashboard/project activity rows principally expose stored stage/status rather than a consistent current next action. These belong in the consistency sweep, not a broad visual redesign. Preserve Nexus assets, palette and typography.

### AF-01 — operational assistance — Critical, confirmed context deficiency

The existing assistant is suitable for bounded engineering explanations: original requirements, current artifact texts, selected document revision, project context, direction, findings, notes and four previous exchanges are available. Engineering explanation access is read-only source access, not access to the private Factory workspace (S12/S13).

The actual prompt projection does not supply an authoritative current engineering stage separate from the artificial `clarification` invocation stage, workflow status/message, unresolved clarification request, execution liveness, recent decision timeline, current provider reasons, diagnostic result/output, target-layout acceptance status or available UI controls/routes. Factory onboarding and actual navigation documentation are also not automatically supplied. Some facts can be inferred from reports, but those reports reflect older snapshots. The diagnostic summary added to `_request` is dropped by the prompt allowlist. Supplying ever more historical reports cannot solve missing authority and navigation context.

Ask is hidden while running and during reconciliation, although determining whether execution is active is a representative operational question. Do not solve that by allowing a second concurrent specialist invocation or waiving reconciliation. Display deterministic execution and next-action explanations in those states; offer approved AI interpretation when the existing gate permits it.

Propose a shared, time-labelled controller context summary and a small implemented-action catalogue used by both UI and assistant. It must describe actual labels, availability, prerequisites and consequences, and bind to the exact approved request. Supply curated operational documentation, relevant evidence excerpts and selected exchanges by question context, with explicit truncation/provenance. Validate any assistant action reference against that catalogue before rendering an action control. Narrative recommendations remain untrusted. No authority to invoke, install, configure, resolve or continue should pass to the assistant.

## 6. Related defects, risks and dependencies

| ID | Classification | Consequence / proposed treatment |
| --- | --- | --- |
| REL-01 | Confirmed: environment revision 3 points to revision-2 diagnostic evidence; readiness ignores it | Show diagnostic staleness independently of invocation availability; enforce declared prerequisites for human-action resolution and dependent write continuation |
| REL-02 | Confirmed: eligibility GET crosses the read/write boundary | Repair before UI polishing; potential lost events and overwriting of execution evidence make this more than a label issue |
| REL-03 | Confirmed: raw evidence selected as outstanding questions | Restrict clarification summary to actual request data; retain evidence in existing viewer |
| REL-04 | Confirmed: historical clarification fallback uses the most recent run | Retain explicit request identity/status so a later explanatory invocation cannot obscure a legacy outstanding request; annotate unresolved legacy data rather than guessing resolution |
| REL-05 | Confirmed: assistance unavailable at recovery/running gates | Provide deterministic help in all states; preserve single-invocation/security gates |
| REL-06 | Confirmed: evidence is eagerly materialised; reading areas are bounded separately | Add targeted deferred inspection for large artifacts, without a new evidence store |
| REL-07 | Confirmed dependency: process and compatibility fingerprints invalidate approvals when protected definitions/transport change | Plan update compatibility explicitly; preserve engineering work rather than forcing fresh planning for presentation changes |

A major delivery risk is accidental process-baseline invalidation. `load_process` hashes workflow roles, all policies and templates; `_request` rejects changed process hashes. Updating hashed engineering roles/templates to improve structured requests could force the paused activity into replan. Changing `execution.py`, `backends.py`, `configuration.py` or the compatibility assessor also invalidates native compatibility by design. These are separate effects: retain process continuity where definitions remain unchanged, and require fresh compatibility verification/acceptance when the boundary contract changes. Do not copy old acceptances or overwrite hashes to make the UI green.

Evidence limitations: no live Factory session/browser interaction was exercised; no real invocation race replay or host process liveness was asserted from this sandbox's PID namespace; no fresh native compatibility check, actual dependency validation, mobile/keyboard walkthrough or real resumption was performed. Recommendations for those behaviours require implementation and human acceptance.

## 7. Verification performed

Disposable probe `/tmp/factory_assessment_probe.py` created fixture `/tmp/factory-assessment-7z96tq_b`. It reproduced the GET/startup recovery mutation and subsequent active-process contradiction, then generated a representative clarification page through the maintained endpoint. A temporary injected browser measurement script only measured that fixture page. Chrome headless rendered local HTML with the actual local CSS/JavaScript and Nexus assets; the screenshot was visually inspected. Temporary HTML, DOM, screenshot and result JSON remain in that `/tmp` directory and are not permanent repository evidence. The concrete findings and method are recorded here so the report does not rely on their retention. This was an offline rendered-page examination, not a complete interactive browser acceptance test or a claim that the real Manager experience passes.

Maintained command:

```text
python -m pytest -q tests/test_oa15_26.py tests/test_manager_usability.py tests/test_ui_documents.py tests/test_execution.py
105 passed, 1 failed, 1 skipped in 86.14s
```

The failure was snap Node refusing startup in the restricted development sandbox; the skip was unavailable Bubblewrap network namespace startup. With approved sandbox escalation, only those affected checks were rerun:

```text
python -m pytest -q tests/test_manager_usability.py::test_template_switch_preserves_manager_edits tests/test_execution.py::test_offline_boundary_probe
2 passed in 0.56s
```

All 107 selected checks therefore passed across these executions. They use disposable/fake execution fixtures, including manifest-to-provisioning preservation coverage; they do not prove the newly proposed workflow or adequate usability. No maintained tests or application source were changed. Initial Git status was clean. A read-only checkpoint of 12 real profile/state/report/diagnostic/index files was captured before report drafting and checked again at completion: all 12 hashes were unchanged. Final workspace inspection showed only these two new assessment/plan documents. Their relative file references resolve; whitespace validation passed. This checkpoint covers those selected records, not an exhaustive filesystem integrity audit.

## 8. Manager decisions and stopping point

The agreed information architecture, explicit authority, reuse and constraints are already settled by this commission. Remaining design decisions, with recommended defaults, are:

1. **Resolution approval:** accept a combined “Accept provisioning and resolve this clarification” option only when prerequisites are complete; otherwise accept provisioning once and later explicitly resolve the same request. Never silently consume it.
2. **Diagnostic policy:** require current successful configured diagnostics for a dependency/environment action that declares them and for its dependent write continuation; preserve read-only assistance when safe, and distinguish unconfigured diagnostics from success. This adds a readiness rule and should be authorised explicitly with implementation.
3. **Legacy continuity:** recognise the real activity's recorded provisioning response as historical resolution under the old rules, with provenance. Do not reopen it or require retrospective approvals. Any new prerequisite must be shown as an environment requirement, not invented unfinished engineering work.
4. **Process compatibility:** keep hashed engineering process content stable wherever feasible. If a necessary definition change cannot be backward compatible, return with a concrete, narrowly scoped Manager approval proposal preserving the existing reviewed plan/stage; no silent baseline replacement or mandatory repetition of completed planning.

Implementation, real project diagnostics and continuation remain separately authorised work. Stop after these assessment/plan documents. No restart is required to consume Markdown reports; loading a future application update is an owner operational responsibility.
