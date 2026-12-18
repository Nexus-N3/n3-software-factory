# N3 Software Factory — Local UI onboarding

The application supports registered native engineering, documentation and operational guidance alongside disposable simulation. See [the native workflow](onboarding.md#7-restricted-native-workflow) for project preparation, compatibility and approval.

## Documents, correction requests and questions

You can supply Word (.docx), PDF, Markdown, UTF-8 plain text, PNG or JPEG files when registering a project, commissioning work or providing direction. The project and activity show links to the retained originals. The Factory includes extracted text, relevant image attachments and any extraction limits in the specialist context. PDF import requires Poppler utilities (`pdfinfo`, `pdftotext`, `pdftoppm`), Bubblewrap and `prlimit` on the local host. The PDF processor runs without command networking and receives only the supplied PDF. A scanned page can be supplied as an image for specialist interpretation.

Use **Request a correction** for a defect or refinement inside the reviewed outcome. Describe the observable problem and add any supporting documents. Approve the proposed correction invocation separately. The independent reviewer verifies the result. For a separate feature or materially different objective, use **Commission a new activity** in the project or from the related activity. Use **Provide direction** when you explicitly want to reassess the current scope.

Use **Ask the Factory** to enter a question and select a report revision or enter a source or finding reference. Review the short question preview and choose **Approve one explanation**. The latest answer appears on the activity and earlier exchanges stay in its history.

## Install and launch

Follow the isolated Python 3.12 virtual-environment procedure in [Team onboarding](onboarding.md). Install `.[test,ui,ui-test]` during provisioning, then run `python -m pip check` and `python -m pytest`. FastAPI, Uvicorn, Jinja2 and markdown-it-py are optional runtime packages; httpx is used by the existing FastAPI TestClient tests. Starlette 1.10 emits a dependency deprecation warning for its httpx fallback; this warning is retained rather than changing the test client or adding a new dependency during this refinement. Do not inherit system packages or download packages during verification. CLI-only installs do not need UI packages; skipped UI tests do not establish UI acceptance.

Use a new disposable fixture as described in the main onboarding guide:

```bash
export DEMO_ROOT=$(mktemp -d)
export HARNESS_HOME="$DEMO_ROOT/workspace"
python examples/create_fixture.py "$DEMO_ROOT/target"
harness project register demo --repo "$DEMO_ROOT/target" --fixture
harness ui
```

Open `http://127.0.0.1:8765/` in your browser. The service listens only on that loopback address, not your LAN. For a different port, use `harness ui --port 8766` and the corresponding exact numeric loopback URL. Do not proxy or expose this application remotely. Only one local operator is supported. Stop with Ctrl+C in the terminal; an approved simulated invocation is allowed to finish on graceful shutdown. Use only the supported cancellation control when available; never assume a cancellation request establishes termination. After an interruption use the explicit recovery control and inspect the evidence before resuming; there is no automatic retry or rollback. The simulated provider has no live subprocess or cancellation feature. Registered engineering, documentation and operational guidance activities use the gated native provider and its cancellation and recovery controls.

## Walkthrough

1. Open Dashboard. Confirm the project, status counts, attention items and recent recorded events. Use **Register project** near the top to open the registration modal if needed. The disposable marker and copyable fixture setup command are described there and in Team onboarding. Select `demo`, then **Start activity** to open the creation modal. Supply an activity name and stable identifier. Create an engineering activity with the Markdown from `examples/requirements.md` (paste or use the local file picker). Select the new activity.
2. Select **Preview next action**. Inspect the role, access, source snapshot, scope, restrictions and exact inputs. Type `APPROVE` and submit. This runs exactly one simulated stage. The report and history update; the next stage remains unapproved.
3. Select the implementation plan in Documents. Add a section reference and comment. Feedback on the plan returns the activity to planning. Review a new preview and approve planning separately. The original report remains available. Compare the revisions and record a feedback status with a reason if appropriate. Simulated responses acknowledge comments but do not perform actual analysis.
4. Approve the plan review, implementation and independent review individually. Choose **Approve correction** for the synthetic regression DEMO-01 and **Defer finding** for the optional DEMO-02, then separately approve corrections and acceptance. Confirm the closure decision. These are fixture edits only.
5. Create a documentation activity from `examples/documentation.md`; approve the draft and review separately, inspect the reports and close. Optionally preview a transfer of an accepted Markdown guide into a new path in the disposable fixture, then explicitly approve it.
6. Register a context-only project (blank repository path), create an operational-guidance activity from `examples/operations.md`, approve guide generation, record a redacted fictional blocked step, request assistance and approve its invocation. Record human-reported closure without claiming external success.
7. In another terminal using the same workspace, run `harness recent`, `harness project status demo`, and `harness activity status demo ACTIVITY`. Confirm records and comments are shared. If a simulated invocation holds the controller lock, CLI mutations are refused; retry after it finishes.
8. Check the dashboard and document reader on your desktop and a narrower viewport, navigate with the keyboard, and verify focus, contrast and controls. The owner's original `Nexus_icon_light_and_blue.png` is bundled locally for the header and favicon. Confirm proportional logo sizing, header wrapping and favicon display before visual branding acceptance.

Only redacted requirements and observations belong in the workspace; the interface has no automatic secret detection. Never submit credentials or real private infrastructure configuration. Activity records remain local. The UI does not serve arbitrary workspace files. Exact approval inputs intentionally include the supplied project context and reports; inspect them only in your own local session. The loopback/session controls do not protect against malicious processes running as your OS user. The controller performs explicitly approved local Git preparation and commits. Remote and deployment operations require separate authority.

## Workspace navigation and decisions

The document navigation groups logical documents by engineering stage, opens their latest revisions and shows each document once. The latest generated report is selected after a completed invocation. Choose a previous revision in the viewer; comparison offers revisions of the same document. Hashes, identifiers and storage paths are under Technical details.

The sticky action bar keeps the current action and **More actions** accessible when reading long reports. Actions needing input open a modal: revision requests, requirements revisions, pause/resume, closure and abandonment. An agent still requires the separate approval preview and explicit `APPROVE` every time. New input invalidates outstanding previews.

Planners propose maintained local checks for independent review. An approved native invocation can investigate, troubleshoot and rerun ordinary local checks within its authority and budget. Use **Local validation** to record any explicit exclusions, including `[]` to exclude all. A material change of validation approach requires fresh planning and review. **Try it** provides runnable instructions, actual results and limitations. Simulation supplies demonstration reports.

For retained plans created before structured proposals existed, the same section offers an explicit owner declaration that the entered commands were already assessed in the cited plan and independent review. Verify both reports, enter the exact command strings as a JSON array, check the declaration and record a reason. Saving appends evidence and invalidates earlier previews; it preserves the existing stage and reports. This does not substitute for review of a new validation approach. CLI parity: `harness activity validation PROJECT ACTIVITY` displays commands, references and a digest; supply `--commands '["exact reviewed command"]' --digest DIGEST --reason 'review evidence'`, adding `--legacy-reviewed` only for that legacy declaration. Obtain a fresh `next --preview` and approve the invocation separately.

POST actions show a loading message and indicator immediately and prevent duplicate submission. A failed request retains entered values, shows the error and restores available controls. A connection error can leave the result uncertain: inspect activity state before submitting again. Monitoring and cancellation keep their existing independent controls; no failed action automatically retries. Latest execution status describes that invocation, while the activity stage/status describes the workflow. Active elapsed times use whole seconds. The running panel prioritizes requested settings, startup/execution status, timing, live activity and cancellation; completion metadata and token usage remain in terminal details and evidence. Reported zero remains zero. Raw evidence stays in technical details.

The right panel has **Findings** and **Feedback** tabs. Feedback includes all revisions of the selected document and links to the original revision. Submitted finding forms become decision summaries; use **Change decision** where permitted, with a reason. Deferred and resolved findings retain evidence and impact. Generic deferral of a mandatory blocker still prevents closure. Rejection or deferral can explicitly address blocking implications within the current outcome and authority, with a rationale; **Accept risk or tradeoff** explicitly accepts the consequences. These remain Manager dispositions, never independent resolution. Material changes use the existing revision mechanisms; execution-security checks still apply.

You can read documents and add feedback while paused. New feedback after final engineering/documentation review preserves the pause but requires a fresh review when resumed; the previous acceptance cannot be used to close. Reopening feedback has the same effect. Marking already-reviewed feedback resolved or deferred records an administrative acknowledgement, without requiring another review. It cannot cancel a review already pending or bypass a mandatory finding. Use new feedback or reopen a concern for a substantive acceptance issue; a status-change reason is an audit explanation. Every status change still invalidates outstanding previews. Each agent invocation continues to require explicit approval.

Documentation transfer previews bind the activity version and the accepted document/closure identities as well as the repository, changes and snapshot. After replanning or renewed acceptance, obtain a new preview even if the document text is identical. Owner closure revisions follow recorded closure chronology, and Latest uses the current artifact reference; older reports remain selectable.

**Activity history** expands a single timeline of runs, approvals, feedback, revision reasons and owner decisions. Dashboard recent activity is limited to five events. **History** opens a paginated cross-project history with project, activity, UTC date and event filters; project/activity registers also paginate. Legacy activities use their identifier when no separate name was recorded.

The dashboard's bounded attention list includes running activities first, followed by blocked work and owner decisions. Within a status it shows the oldest recorded waiting timestamp first; running work uses its recorded start time. Use the activity register and filters for the full list.

The simulated walkthrough covers documentation drafting, review and transfer and includes fictional operational instructions. Use the native workflow and the practical scenarios in the realignment report to evaluate genuine engineering outcomes.

## B3 Settings, invocations and recovery

Open **Settings** from the existing navigation. Select factory model/effort and
optional specialist defaults, or explicitly inherit either factory field. The page
shows effective values, per-field provenance, catalog provenance and settings
revision. Select **Save settings explicitly**. A stale revision or invalid stored
choice produces a visible error; reload and inspect before saving again. There is
no automatic model substitution or stored-choice migration. Bundled support does
not establish authenticated account availability. The initial setting remains
`gpt-6.1-sol` / `medium`; `ultra` is not admitted.

The existing next-action bar now offers the provider and an expandable invocation
configuration control. Inherited effective values and provenance remain visible;
overrides apply to one invocation. Select **Preview next action** after choosing.
A new configuration preview invalidates the older run ticket. The preview shows
the engineering objective, specialist/stage, provider, requested model/effort,
repository authority, approved engineering scope/findings, verification resources
and limits. Complete bound inputs remain under **Exact approval inputs**. Approve
once with `APPROVE`; the worker uses the ticket's exact provider/overrides.

Simulation provides synthetic evidence. Codex requires explicit invocation approval and compatible authority. Repository
eligibility and compatibility errors remain controller-enforced. **Execution
readiness** explains installed compatibility, workflow admission and applicable target write verification. Current compatible activities can obtain a single executable approval after readiness and effective policy checks. Account/model execution and specialist competence remain subject to separate operational acceptance. Readiness/settings inspection starts no specialist invocation.

Documentation uses read-only target authority through draft, independent review and selected revision. Operational guide, assistance and guide review use supplied context with no repository/dependency grants, shell tools or command networking. Humans execute external guide commands and submit observations through the existing controls. The same paths support context-only projects without a repository. See [native documentation and guidance](onboarding.md#native-documentation-and-operational-guidance) for CLI equivalents and acceptance prerequisites.

While running, monitoring displays the specialist/stage, provider, requested
configuration, start time, elapsed duration, execution state, sanitised bounded
command events, bounded command output and available activity. Completion usage stays in terminal details and evidence. Local polling stays readable while the
controller guard is held. There is no percentage estimate. A not-yet-ready
supervisor is reported explicitly. A supported **Request cancellation** includes
the exact active invocation and existing session/CSRF controls. The response means
requested, not terminated. Inspect the terminal outcome and required recovery.

Ordinary successful runs continue with the existing next-stage approval. A failed
unchanged deterministic no-start run permits explicit resume and a fresh approval.
A rejected response with established termination and verified unchanged
repository permits explicit recovery of its existing stage, as described below.
Other failures/drift may require **Repository recovery**. Known cleanup goes
straight to **Preview repository reconciliation**. Review observed/cumulative
changes and provenance, supply a reason, then separately type `APPROVE` to adopt
that repository state for new planning. All review/approval gates remain.

Unknown termination first explains that source inspection is not yet permitted.
Verify all invocation processes stopped yourself; type `STOPPED` with a reason to
record that statement only. It binds the displayed invocation and execution
evidence. Then obtain the repository preview and separately approve adoption with
another reason. Changed execution evidence, a live supervisor or changed source
invalidates the applicable action. Resume/replan cannot bypass reconciliation.
The factory never automatically repairs or discards repository changes.

The document sidebar's collapsed **Execution evidence** opens allowlisted stored
execution, outcome, changes, repository source hashes, structured result and diff
artifacts in the central viewer. Evidence is escaped plain text and limited to
200,000 characters per artifact with truncation marked; no arbitrary-file route
exists. Report revision navigation, findings and report feedback remain intact.
**Invocation evidence** expands summaries plus full approval/configuration inputs.
Requested and independently reported actual configuration remain distinct. Missing
actual values are explained as a provider limitation; raw null fields remain in evidence. Latest execution details and activity history stay collapsed outside a
running invocation so engineering reports and owner decisions remain primary.

Full browser/HTTP acceptance remains a normal-terminal owner check where the
restricted runner stalls. Run the existing `python -m pytest -q` without changing
security settings or dependencies. The implementation report lists supported
verification separately from that outstanding acceptance.

## Owner work and current interface

Unrelated protected owner work may remain in the repository during engineering. Relevant owner paths can be included through reviewed adoption. Unexpected drift remains blocking; existing native write-profile compatibility and exact invocation approvals remain mandatory. See the [refinement report](reviews_and_reports/2026-12-16-protected-owner-work-and-ui-refinement-report.md) for verification and remaining readiness requirements.

The provider selection is remembered per activity in this browser's local storage. Returning, refreshing or cancelling a preview preserves it. If Codex becomes unavailable it stays selected, with the blocker and owner action shown; it does not fall back to simulation. With browser storage unavailable, the page starts from the last recorded invocation's provider. A browser preference never authorises execution.

Approval objectives render as safe Markdown. Model/reasoning provenance identifies factory defaults, specialist defaults or this invocation. Exact bound inputs and digests remain in technical details. Repository recovery is presented as **Review repository state**, then **Confirm repository state and resume planning**; this still performs the existing reconciliation and replan, with explicit approval. An empty observation is labelled as no observed changes.

Settings show the Codex version, compatibility status, latest assessment summary, last owner acceptance and required action. Individual checks, evidence and limitations are collapsed by default. **Awaiting approval** is a display label; compatibility acceptance behaviour is unchanged.

Execution shows requested model/reasoning, startup or active state, times and command activity. Terminal details show usage, failures and repository verification. Missing actual execution settings are never inferred from requested settings. Raw evidence and downloads remain in technical details and invocation history. A repository diff against HEAD may include pre-existing owner changes; changes.json records invocation/activity deltas and owner-input attribution. Live polling, elapsed time, cancellation and terminal refresh retain their existing controls.


## Operational acceptance corrections

After approving an invocation, the activity immediately displays **Preparing authorized invocation** while the worker validates and prepares it. This does not claim that a specialist process has started. Native progress distinguishes starting from running, completion, failure and cancellation. A cancellation request still needs confirmed termination. Review the chronological activity list for command starts, finishes, exit status, duration where both events exist, and expandable bounded output. Potentially sensitive commands/outputs are withheld by conservative pattern checks; reasoning and raw agent messages are excluded. Existing runs cannot recover command text that was never retained.

The ordinary approval summary shows current Manager direction, including retained text extracts, alongside the engineering objective. Exact inputs and hashes remain available below it. Maintained validation commands must stay portable: the Factory supplies TMPDIR; ordinary project testing and temporary-file mechanisms should not need Factory-specific code.

At **plan review**, independent review remains recommended. To accept the current plan without it, select **Review Manager plan acceptance without independent review**, inspect the scope, validation proposal, current direction and technical inputs, provide a rationale and type `APPROVE`. This records **Skipped by Manager**, preserving prior reviews and all findings. Approved unresolved corrections and findings without an explicit disposition of blocking implications prevent bypass. For **Reject finding** or **Defer finding**, select the blocking-implications acknowledgement and explain the consequences to permit progression within current authority; **Accept risk or tradeoff** records that acceptance directly. A generic rejection or deferral remains blocking. Earlier decisions are not retroactively waived. After a changes-required plan review, addressing all blocking plan findings makes the existing plan available for explicit acceptance without another planning invocation, unless replanning or another run has superseded that review. No finding is silently resolved. Git preparation, write-profile compatibility and the implementation invocation require their own decisions. New/revised plans may use the same option when awaiting plan review. A subsequent genuine independent review records its own assurance disposition.

For a rejected response with no repository changes, use **Review recovery of current stage**. The preview checks the approved original request, stopped supervisor, retained integrity evidence and a fresh repository observation. If eligible, provide a rationale and type `APPROVE`. This retains the current plan, findings and stage, adopts the displayed current process baseline where permitted, and grants no invocation or Git authority. The rejected response remains rejected. Changed repositories, uncertain termination, unreliable observations or incompatible reviewed process baselines remain blocking. Use normal repository reconciliation when recovery is ineligible; do not edit workflow JSON.

Open **Rejected specialist responses** in Documents to inspect an explicitly selected retained response as escaped diagnostic text. It is not an accepted report. **Invocation evidence** retains diagnostic downloads, controller outcome/error, transport outcome and repository observations separately. Private response content is not automatically placed in the specialist prompt.

The global **Codex account status** link opens Settings. **Check Codex account status** reads the installed supported account usage RPC through existing native authentication, without a model turn. Each supplied window shows remaining percentage, reset time and low-capacity notice at 20% or less. Results are clearly labeled with the last successful status-check time. They describe the account and capacity reported then; the Manager decides when to check again. No continuous verification, snapshot expiry or session monitoring is performed. Unsupported methods, authentication/policy errors or missing windows produce an explicit unavailable state, never a token-based estimate. Failed checks explicitly report an unsuccessful attempt, remove old percentages and retain the historical last successful check time. Invalid or unreadable saved status is unavailable and cannot block ordinary Factory pages; a successful explicit check replaces it. Refresh is manual; no background monitor, new authentication or automatic specialist progression is introduced.

Changes to native transport or assessor source invalidate the existing compatibility acceptance by fingerprint. After the owner restarts the Factory on corrected code, review Settings and reassess/accept compatibility as required. Existing process-bound activities may also need an explicitly authorized process baseline decision; same-stage response recovery supports the blocked acceptance review described in the implementation report. No recovery or restart is performed by development tests.

## Manager editing, clarification and documentation delivery

Before the first invocation is authorised, open **Edit initial request** to correct the brief, retain or remove attachments, and add supporting documents. Saving keeps earlier draft versions and invalidates earlier previews. The approved requirements and attachments are sealed with the first authorised invocation. Later changes use **Revise requirements**.

In **Select existing project knowledge**, choose relevant requirements, accepted documentation or engineering reports from this project. The next approval shows their source activities, exact stored revision paths and hashes. Selection retains those revisions even when the source activity later changes. Operational guidance still receives supplied context only, with no repository grant.

When a specialist requests clarification, use **Respond to clarification**. The original request appears concisely with links to retained reports; technical evidence is collapsed by default. Answers and optional attachments enter the next specialist request with their originating invocation recorded. Saving an answer leaves requirements unchanged and does not run anything. **Request revision / replan** separately records the administrative decision reason and the substantive revision instructions sent to the specialist.

In an invocation approval, open **Amend proposed invocation** to add direction, supply context or invocation-specific instructions, and change supported model, reasoning or time-limit settings. Engineering validation command amendments require a reason and are labelled Manager proposals rather than independently reviewed commands. Use the existing requirements/scope revision flow for material changes. **Regenerate proposed action** invalidates the earlier proposal; review the new exact inputs and explicitly authorise it. Fixed policies and permissions remain controller-owned.

Generated tutorials, practical examples and guides have **Edit**, **Preview**, **Save revision** and **Cancel** controls. Saving creates a Manager-authored revision and marks its review outstanding. Earlier specialist output, review reports and decisions remain available through revisions, comparison and history. Review findings and execution evidence cannot be edited this way. At applicable review gates, independent review remains the recommended default. Alternatively, preview **Manager acceptance without independent review**, record a rationale, and explicitly approve that decision. Findings require their own dispositions, and repository/security checks still apply. Final closure remains an explicit Manager action.

After documentation acceptance, documents may remain in Factory storage. Use the individual **Export** actions to download accepted files, or select deliverables and their repository destinations (initially `docs/` defaults). Preview exact revisions, contents and destination state before authorising delivery. Delivery currently creates new Markdown files only; existing files, unsafe paths and symlink destinations are refused. Internal reviews and evidence are excluded. Copying files and committing them are separate decisions: **Review local documentation commit** prepares an exact local commit preview using the existing controlled Git mechanism. No specialist invocation, push, merge, publication or deployment is involved. Interrupted or inconsistent delivery is preserved for inspection and blocks further delivery.

**Try it** and **Inspect it** display the registered repository and a copyable, shell-quoted `cd` command. Portable commands in project documents remain unchanged. Long documents use **Previous page**, **Next page** and a page count, with scrolling for oversized paragraphs, tables and code blocks; revision selection, comparison, feedback and hashes still refer to the complete stored document. Status labels distinguish Manager action, clarification, running, failure, acceptance and repository delivery; colour supplements these labels.


## Manager workflow and operational assistance

Start with **Current activity**: objective, current engineering stage, completed milestones, previous clarification resolution and next required action. The next action explains why it is needed and what it authorises. The workflow strip retains historical run outcomes, with resolved clarification clearly annotated. Historical reports describe their original snapshots; the current overview determines readiness.

Global **Factory Settings** contains account/capacity, installed Codex compatibility and model/specialist defaults. Each project has a prominent **Project settings** action for its repository information, approved environment resources and write compatibility. Old project-settings bookmarks redirect to the project location. Within an activity, **Project environment** and **Verify write access** open the same forms in a large dialog. Path and resource-variable rows simplify ordinary editing; server-side validation is unchanged. Saving, running diagnostics or accepting compatibility returns to the same activity/document and reopens the dialog. **Return to activity** or Escape closes it and restores focus. Errors retain the current form edits.

When **Human action required** appears, read its original instructions and follow the completed/outstanding steps. Dependency installation remains a separately authorised human action. Refresh approved resources after installation, **Run diagnostics**, **Review provisioning**, and **Verify write access** as indicated. Accepting provisioning retains the open clarification until explicit resolution. Already accepted provisioning is not requested again. After remaining prerequisites, choose **Resolve clarification**, review its effect and explicitly approve. An eligible combined provisioning/resolution preview offers one clearly labelled decision. Continuing implementation always needs a separate invocation approval.

**Ask the Factory** stays visible throughout engineering activity operation. Routine next-action and execution guidance is deterministic and requires no specialist. While a specialist is running, requirements remain unsealed or recovery prevents a safe read-only invocation, the button explains its unavailability through **How to proceed · operational help**. The Factory never launches a concurrent assistant. Once permitted, questions use current controller facts, actual available controls, relevant engineering excerpts, exact report references and retained exchanges. Explanations may recommend a resource configuration but cannot apply it. **Review environment proposal** validates and previews exact current-to-proposed resources; only separate Manager approval saves them. Run diagnostics explicitly afterward.

New explanations open in the existing document viewer with the original question. **Ask a follow-up** binds the selected answer even after later executions. **Return to current activity** restores the current overview and engineering document. Historical questions, answers and revisions remain accessible. Explanation text is displayed once and never becomes Manager direction automatically.

Use document/revision selection and bounded scrolling for long reports and diffs. **Invocation evidence** links load one allowlisted artifact into the viewer rather than expanding every raw result into the main activity. The viewer marks display limits; **Download full retained artifact** preserves original bytes up to the stated 32 MB bound. Larger retained artifacts remain in the private workspace. Collapsed evidence remains bound to the exact approval; presentation does not weaken stale-preview, scope, repository, cleanup or compatibility checks.

For acceptance, use a disposable project to exercise a dependency request through provisioning, resource editing, a failed and successful diagnostic, changed write-layout acceptance, explicit resolution and separately approved continuation. Check keyboard focus/Escape, a laptop and narrow viewport, actual 200% browser zoom, large evidence and historical explanations. Simulated and fixture diagnostics must be labelled as such; they do not prove installed native-model operation or final Manager browser acceptance.
