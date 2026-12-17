# N3 Software Factory — UI refinement review corrections

15 December 2026 · Simulated local execution only · Corrections and self-verification complete; separate final review pending

## Scope and baseline

Implemented the owner-approved REV-001–004 corrections and the limited governance, dashboard attention and history aggregation improvements. Inputs were requirements v0.6, implementation plan v0.3 including P6, `AGENTS.md`, policies and workflows, the [UI refinement implementation report](2026-12-15-ui-refinement-implementation-report.md), and the independent review returned in the preceding conversation. The independent review was supplied as the review response, rather than a separate repository report file; its stable finding IDs are retained below.

The supplied checkout has no accessible Git baseline. A pre-correction snapshot of source, tests, documentation and policies was retained at `/tmp/n3-ui-corrections-baseline` and used for change inspection. The earlier `/tmp/n3-ui-refinement-baseline` was used only to verify the two approved policy wording reversions. Historical implementation reports, requirements, plan, immutable activity reports and unrelated implementation changes were preserved.

The owner previously executed the complete pre-correction maintained suite outside Codex: **39 passed, one warning in 30.24 seconds**. This is historical owner evidence, not a result for the corrected revision.

## Correction traceability

### REV-001 — Acceptance integrity across pause/resume

**Root cause:** `_review_again()` examined only the visible status. Feedback could be added while paused, leaving `paused_from = ready-to-close`; resume then restored eligibility based on the older review.

**Correction:** the shared controller examines the saved workflow status when paused. New feedback after final engineering/documentation review preserves `paused`, changes the resume destination to `awaiting`, and sets `acceptance` or `doc-review` as appropriate. Resume therefore cannot restore the invalidated acceptance state. No new persistence flag or feedback prohibition was needed.

Feedback remains available while paused. Existing save/version invalidation and feedback/decision audit records remain. Administrative resolution cannot undo the pending review. Closure still checks the authoritative workflow status, mandatory findings, source snapshot, report hashes and process digest.

**Regression evidence:** both engineering and documentation tests cover final review, pause, feedback, acknowledgement while paused, controller restart, resume, rejection of premature closure, separately approved review and closure. Original report bytes remain unchanged.

### REV-002 — Documentation transfer approval integrity

**Root cause:** transfer previews bound only repository, proposed content and source snapshot. Identical regeneration could recreate that binding after a complete intervening replan/review/acceptance cycle.

**Correction:** the existing transfer request/digest now also binds:

- Full project/kind/activity identity.
- Activity `approval_version`, defaulting to zero for older records.
- Each selected accepted artifact record, including immutable report path, digest and originating run.
- The owner closure artifact identifying acceptance.
- Authorised repository, exact proposed changes and applicable repository snapshot digest.

After confirmation, the controller re-reads state, checks the version, accepted references, closed status and project profile, and verifies report contents before application. Existing locking, fixture restrictions, protected paths, new-Markdown-only checks and source-drift checks remain. No second approval framework was introduced.

CLI previews now display the activity/version, accepted artifact paths/digests, owner acceptance reference and request digest. The UI continues to display exact approval inputs and use its existing one-use preview ticket. Approved transfer evidence retains `request.json` alongside the existing mapping/application evidence; the decision records its request digest.

**Regression evidence:** a controller mutation during confirmation is rejected. Following replanning, identical regeneration and renewed acceptance, the document content and repository snapshot remain equal but the old binding is rejected without creating the target file. A fresh binding succeeds, and the retained request matches the decision digest.

### REV-003 — Proportionate feedback review requirements

**Root cause:** all feedback status changes called `_review_again()`, including acknowledging feedback already considered by the final reviewer.

**Explicit controller rules:**

| Action/state | Result |
| --- | --- |
| New feedback after final engineering/documentation review | Invalidate closure eligibility and require a fresh review. |
| Reopen resolved/deferred feedback after final review | Same requirement: reopening represents an active concern. |
| Either action while paused from final-review readiness | Preserve the pause and resume into the required review. |
| Mark feedback resolved or deferred | Record an administrative owner response; do not create an additional review requirement. |
| Administrative response while review is already pending | Keep the existing review requirement. |
| Any changed feedback status | Preserve reason/history and increment approval version, invalidating outstanding previews. |

No significance classifier or new workflow was added. A substantive concern must be entered as new feedback or reopened; an acknowledgement reason explains the administrative decision. Feedback responses do not resolve structured findings or override mandatory-finding checks. Existing planning bindings and operational guidance's human-action/optional guide-review contract are unchanged.

**Regression evidence:** reviewed feedback can be acknowledged without another run or loss of closure eligibility, both paused and unpaused. Reopening requires review; later deferral cannot clear that requirement. A pre-status-change preview is rejected. A separate regression confirms acknowledgement cannot bypass a mandatory finding.

### REV-004 — Closure report revision ordering

**Root cause:** closure reports have no agent run ID, so the document ordering fallback sorted their random directory names.

**Correction:** new owner closure decisions link their immutable report path and recorded decision time; the current artifact also retains its creation time. The existing document projection uses recorded closure decisions for ordering. For older records without a report link, it correlates the exact recorded owner reason and outcome with the retained report prefix. The authoritative current closure reference wins latest selection, including default selection for a closed/abandoned activity. Earlier reports remain selectable and unchanged.

The report projection was moved from the application closure to a module-level function in the same `web.py`, allowing focused tests without an HTTP client. This is the existing navigation mechanism, not a new document service.

**Legacy limit:** if historical provenance is incomplete, or repeated identical reasons cannot be distinguished, retained file timestamps provide a fallback. The current artifact remains authoritative even then. Exact chronology cannot be reconstructed from missing or ambiguous historical provenance; no timestamps or historical records are invented or rewritten.

**Regression evidence:** three closures use deliberately reverse-ordered UUIDs and file timestamps. Tests verify chronological revisions, current selection, preservation of report bytes, reason-based legacy ordering and accessibility of every revision with incomplete legacy metadata. A maintained HTTP regression also checks the actual navigation/default viewer and opening a previous closure; its execution is outstanding here.

## Additional approved improvements

- **Governance terminology:** reverted only `individual decision` to `individual disposition` in `policies/approval.md`, and `proposed decision` to `proposed disposition` in `policies/review.md`. Both files match the pre-refinement policy snapshot. UI, CLI help and current user documentation retain Decision/Status terminology. Digest enforcement is unchanged.
- **Dashboard attention:** the existing 12-item attention preview now includes running activities first, followed by blocked work, ready-to-close, human-action, awaiting-requirements and awaiting work. Within a status, oldest recorded waiting timestamps come first; running work uses its recorded run start, falling back to activity update time. Project/kind/activity identity resolves ties. The Awaiting owner count includes the decision states and excludes running work. Existing full-register filters, pagination and five-event recent history remain.
- **History aggregation:** the history route reuses the already composed and chronologically sorted events from `rows_and_events()`. It no longer constructs and sorts the same history a second time. No cache, database or index was added.

## Changed files

- `README.md`: link to this report.
- `docs/architecture.md`, `docs/onboarding.md`, `docs/ui-onboarding.md`: corrected rules, transfer binding and navigation/attention behaviour.
- `docs/2026-12-15-ui-refinement-corrections-report.md`: this report.
- `policies/approval.md`, `policies/review.md`: only the approved wording reversions.
- `src/engineering_harness/workflow.py`: acceptance invalidation, feedback rules, transfer binding/evidence and closure provenance.
- `src/engineering_harness/web.py`: closure ordering/selection, deterministic attention projection and history reuse.
- `src/engineering_harness/cli.py`: inspectable transfer approval identity and digest.
- `src/engineering_harness/ui/templates/dashboard.html`: use ordered attention including running work and corrected owner count.
- `tests/test_ui_refinement.py`: focused controller regressions.
- `tests/test_ui_documents.py`: pure document/dashboard projection regressions, with optional UI dependency guards.
- `tests/test_ui.py`: closure navigation/default-selection HTTP regression; existing client and fixtures unchanged.

## Actual verification

Commands ran from `engineering-harness` using the existing isolated Python 3.12 environment. No packages were downloaded. Only disposable local repositories and simulated providers were used.

| Command/check | Actual result |
| --- | --- |
| `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_ui_refinement.py tests/test_ui_documents.py` | **13 passed in 14.62 seconds**. |
| `.venv/bin/python -m pytest -q -p no:cacheprovider --ignore=tests/test_ui.py` | **38 passed, 1 skipped in 29.85 seconds**. Includes existing CLI, workflow, approval, repository and provider-boundary regressions. |
| `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_cli.py tests/test_ui_refinement.py::test_transfer_preview_stays_stale_after_identical_regeneration` | **4 passed in 2.00 seconds**, after the final CLI preview addition and confirmation-time mutation assertion. |
| `.venv/bin/python -m pytest --collect-only -q -p no:cacheprovider` | **48 tests collected in 0.30 seconds**, with the retained Starlette/httpx warning. Collection is not execution. |
| Policy/source change inspection | Confirmed only the approved policy wording reversions and listed changes against retained snapshots. |
| Jinja2 template compilation using the existing template directory and application filters | **9 templates compiled**. Static syntax validation only; not HTTP or visual verification. |

The supported suite's single skip is the offline Bubblewrap probe: `bwrap: loopback: Failed to create NETLINK_ROUTE socket: Operation not permitted`. This is missing local OS-boundary evidence, not a pass. The broad supported run preceded the final small CLI display change; the affected CLI/transfer tests passed afterward. No broad repeat was needed.

Nine maintained HTTP tests, including the new closure-navigation regression, were not attempted because the existing TestClient setup is known to stall under this runner's socket restrictions. No client, dependency, sandbox or application workaround was introduced. No successful full-suite or browser result is claimed for this revision.

## Compatibility and remaining verification

All persistence additions are optional fields in existing version-1 JSON records; no migration is required. Older missing approval versions default to zero. Closure decisions without the new path field have the legacy projection fallback. Existing Markdown reports, finding evidence, IDs, CLI commands and aliases remain intact.

Restoring governance wording restores the original process text, not an exemption from process integrity. Activities created against the interim UI-refinement policy digest may require explicit replanning before further invocation or acceptance. Historical activity hashes are not rewritten, and enforcement is not weakened. Existing activity outcomes already recorded under the earlier defects are not retroactively changed; owners should inspect any affected historical acceptance decisions.

The owner should execute the complete maintained `python -m pytest` outside Codex in the documented prepared environment. During the existing browser walkthrough, verify paused feedback/reopening and closure rejection, administrative acknowledgement, a fresh documentation-transfer preview after renewed acceptance, current/previous closure navigation, and the bounded dashboard attention list. A separate final independent review follows this self-verification.

Outstanding/deferred items remain: actual browser/responsive/accessibility verification; original approved Nexus N3 logo; Starlette/httpx dependency maintenance; general template/CSS cleanup; speculative scalability work; and real Codex/provider isolation/integration acceptance. No logo approximation, dependency change, CSS refactor, real-provider enablement or new infrastructure was introduced. Real Codex remains disabled. No commit, push, merge, deployment or publication was performed.

## Supplement — UI-001 original branding asset

15 December 2026 · UI-001 implementation completed; owner visual acceptance and separate final independent review pending.

The owner supplied the original approved `Nexus_icon_light_and_blue.png`, now bundled at `src/engineering_harness/ui/static/Nexus_icon_light_and_blue.png`. This supplement supersedes the earlier outstanding-logo statements; all preceding correction and verification evidence remains historical evidence for REV-001–004.

The unchanged transparent PNG appears in the global application header alongside the Software Factory title, with `alt="Nexus N3"`. Its intrinsic dimensions are **233 × 101**, size **3,013 bytes**, and SHA-256 is `1afacf0d4e15d643a42105ef4b64baf7a298635310e443ff466338c0920891f6`. No recreation, recolouring, cropping or image processing was performed. CSS uses a 64-pixel width on desktop and 48 pixels on smaller screens, with automatic height and no flex shrinking of the image, preserving its aspect ratio. The header wraps below 900 pixels; the sticky activity action bar then uses a zero top offset so it does not depend on a wrapping header's height.

The same small original PNG is referenced as the browser favicon with `type="image/png"` and its actual `233x101` size. A derivative was unnecessary. Both references use the existing local `/assets/` mount; there are no external asset requests or new dependencies. The existing `ui/static/*` package-data rule already includes PNGs and was unchanged.

### Supplementary changed files

- `src/engineering_harness/ui/static/Nexus_icon_light_and_blue.png`: owner-supplied original asset, retained byte for byte.
- `src/engineering_harness/ui/templates/base.html`: header image, accessible brand name and favicon reference.
- `src/engineering_harness/ui/static/factory.css`: scoped logo sizing and header wrapping/associated action-bar offset.
- `docs/ui-onboarding.md`: current bundled-logo description and owner visual check.
- `docs/2026-12-15-ui-refinement-corrections-report.md`: this supplement.

### Supplementary verification

- Inspected the supplied image directly. Verified PNG dimensions, RGBA colour type, original hash and unchanged bytes. This was asset inspection, not browser verification.
- Rendered the shared base template with the existing Jinja2 installation. Parsed the result to verify matching header/favicon paths, intrinsic dimensions, PNG favicon declaration, title and accessibility text. Confirmed the file resolves through Starlette's existing static-file lookup without starting an HTTP client or server.
- Checked proportional desktop/mobile CSS sizing and header wrapping rules by source inspection. No browser layout, favicon rendering, contrast or screen-reader result is claimed.
- Built a wheel and source distribution offline in a disposable copy using the existing `setuptools.build_meta.build_sdist("dist")` and `build_wheel("dist")` backend functions. No package installation or dependency download was needed. Inspected both archives and verified the packaged original PNG is byte-identical; the wheel's header template and stylesheet also match the source. Local artifacts: `/tmp/n3-branding-package-65_o4fkp/source/dist`; build log: `/tmp/n3-branding-package-65_o4fkp/build.log`.
- Preserved REV-001–004 controller/tests and prior verification results. No additional tests or test infrastructure were introduced, and no blocked HTTP suite was attempted for this static branding change.

**Outstanding visual acceptance:** the owner should inspect the header and favicon locally at desktop and smaller widths, including narrow-screen wrapping, proportional logo display, keyboard focus and the activity action bar. UI-001's original-asset implementation is complete; visual acceptance remains pending. Earlier logo approximations were not reintroduced. Real Codex remains disabled. No commit, push, merge, deployment or publication was performed.

## Supplement — FR-001 final verification correction

15 December 2026 · Owner-approved test correction implemented; complete owner verification pending.

Addressed FR-001 from the [final independent review](2026-12-15-ui-refinement-final-review.md). In `tests/test_ui.py`, `test_safe_render_and_interrupted_state` now extracts the rendered `<article class="markdown">` and applies the unsafe image and JavaScript-link assertions to that document content. It separately verifies that the header contains the expected local `Nexus_icon_light_and_blue.png` logo and exactly one image. The original whole-page malicious-script assertion remains. Malicious test inputs, interrupted-state/recovery checks and the existing TestClient fixture are unchanged. No application behaviour, logo, favicon, dependency or REV-001–004 implementation was modified.

**Actual supported verification:** using the existing `.venv/bin/python -B`, a local template-level check rendered the unchanged malicious input through the current Markdown renderer, actual document template fragment and shared base template, then executed the revised assertion block extracted from the maintained test. The positive case passed with the approved logo. Four deliberate negative variations were correctly rejected: an unsafe document image, a JavaScript document link, a missing expected logo and an additional header image. This checks assertion sensitivity; it is not execution of the HTTP fixture or a browser test. No verification script, fixture or test infrastructure was added to the repository.

AST comparisons against the retained pre-correction test snapshot confirmed unchanged malicious input, whole-page script assertion, interruption/recovery assertions and TestClient fixture. The original PNG hash, favicon reference and disabled-provider guard were also checked successfully. An initial one-off verification script selected the wrong AST node and stopped before running assertions; after correcting that diagnostic selection, the checks above passed. This was not an application/test assertion failure.

**Changed files:** only `tests/test_ui.py` and this corrections report. Previous reports and verification evidence are preserved. The known blocked HTTP tests were not attempted; no test-client, transport or sandbox workaround was used. The owner will run the complete maintained suite outside Codex against this final source. No new full-suite result or visual acceptance is claimed. Real Codex remains disabled. No commit, push, merge or deployment was performed.

## Supplement — UI-016 terminal activity state presentation

15 December 2026 · Owner-approved presentation correction implemented and self-verified; local HTTP/visual acceptance pending.

### Cause and correction

The closed-activity investigation established that `factory-test / initial-validation` was correctly closed: acceptance returned ready, the owner decision and valid closure report were persisted, the mandatory finding was resolved, and the optional finding was deferred. The retained `acceptance` execution stage was historical information, not an outstanding review. Templates nevertheless highlighted that stage as current and left Closure unmarked. This interpretation predated the UI refinement.

Two small read-only presentation helpers in the existing `web.py` now derive lifecycle wording and progression without changing authoritative state:

- **Closed:** primary label Closed; retained stage labelled **Last execution stage**; explicit notice that no further closure action is required. Closure is marked completed, with no execution stage identified as the current step. Existing default selection of the authoritative closure report is preserved.
- **Awaiting closure:** agent review completion is distinguished from the outstanding owner decision. Closure is the pending/current step; the retained review stage is identified as the last execution stage. The label derives from existing `ready-to-close` status, not a new lifecycle value.
- **Operational guidance:** its existing `human-action` state is also labelled Awaiting closure where there are no unresolved mandatory findings. The notice explicitly leaves completion of human-led work to the owner, allows continued guidance, and does not infer operational success or mandatory independent guide review. Its other controller-authorised human actions are retained.
- **Abandoned:** primary label Abandoned; retained stage labelled **Stage at abandonment**, because the stage reached may never have executed. Closure is labelled abandoned without acceptance, rather than completed successfully. No stage is identified as currently executing.
- **Recorded progression:** each agent-stage marker requires an actual run record and shows its last recorded outcome. Absent runs say **No recorded execution**, including optional corrections, documentation revisions, independent guide review and assistance. Failed/changes-required outcomes remain visible as outcomes rather than implied acceptance. Earlier recorded runs remain historical evidence, not proof that a new revision has been reviewed. Requirements sealing is derived from its existing hash, and closure completion from the existing lifecycle status.

The dashboard and project register share the corrected table macro, with lifecycle status before execution stage and explicit stage labels. Dashboard attention labels use the same presentation mapping; the status filter continues submitting the original `ready-to-close` value while displaying Awaiting closure. The workspace uses the same lifecycle wording and existing progression indicator. Styling changes are limited to recorded execution, completed closure and abandonment markers.

Closed documentation retains its existing refresh/replan and fixture transfer controls. A running post-closure transfer does not relabel the closed lifecycle as reopened. No control authority or transition was added. Authoritative closure-report selection and explicit earlier-revision selection are unchanged.

### Changed files

- `src/engineering_harness/web.py`: pure presentation helpers and Jinja filter registration only; no route transition or controller change.
- `src/engineering_harness/ui/templates/activity.html`: lifecycle notice, explicit retained-stage label and history-derived progression.
- `src/engineering_harness/ui/templates/macros.html`: shared lifecycle badges and dashboard/project register columns.
- `src/engineering_harness/ui/templates/dashboard.html`: consistent attention labels and human-readable closure filter option with unchanged submitted value.
- `src/engineering_harness/ui/static/factory.css`: scoped progression marker styles.
- `tests/test_ui_documents.py`: nine parameterized cases covering closed, awaiting-closure and abandoned presentation across all three workflow types, rendering the actual dashboard, project and activity templates. Assertions cover skipped stages, pending human closure, absence of terminal current-step markers, preserved documentation controls, active-stage selection and non-mutation of input records.
- `tests/test_ui.py`: additional assertions in existing engineering/operational walkthroughs for authoritative default closure report and terminal presentation. Existing documentation closure-navigation coverage remains.
- `docs/reviews_and_reports/2026-12-15-ui-refinement-corrections-report.md`: this supplement, appended at the report's current owner-organized location.

### Actual verification

From `engineering-harness`, using the existing isolated environment and existing pytest/Jinja mechanisms:

| Check | Actual result |
| --- | --- |
| `.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_ui_documents.py` | **11 passed in 2.19 seconds** during focused implementation verification. |
| `.venv/bin/python -B -m pytest -q -p no:cacheprovider --ignore=tests/test_ui.py` | **47 passed, 1 skipped in 31.07 seconds**, on the final implementation/test changes. Includes all nine new cross-workflow presentation cases and prior supported regression coverage. |
| `.venv/bin/python -B -m pytest --collect-only -q -p no:cacheprovider` | **57 tests collected in 0.27 seconds**, with the retained Starlette/httpx warning. Collection is not execution. |
| Read-only Factory Test template render | Confirmed Closed, Last execution stage: acceptance, completed Closure, no current execution step, no pending closure action, and owner closure report display. No controller operation, browser or HTTP request was performed. |
| Baseline comparison | Controller, repository/process/provider controls, workflow definitions, governance policies and original header/favicon were preserved. The real provider remains disabled. The existing Factory Test activity's state hash remained `c88753b7e081335ee0cef635d05754879df5073636b0b30e2e027d428b2c0eca`. |

The single supported-suite skip is the existing Bubblewrap namespace probe: `bwrap: loopback: Failed to create NETLINK_ROUTE socket: Operation not permitted`. It is not a passed boundary test. The nine HTTP tests were not attempted because of the known restricted-runner TestClient stall. No application, client, dependency or sandbox workaround was introduced. No additional testing framework or service was added.

### Preservation and outstanding checks

Persisted stages, statuses, records, acceptance/closure requirements, approval binding, repository protection and real-provider disablement are unchanged. No new persisted closure stage, schema field, migration or agent invocation was introduced. The actual owner activity was only read and rendered; it was neither reopened nor re-executed. Presentation tests use synthetic in-memory states, including the actual operational `human-action` closure eligibility rather than an invented operational transition.

The owner should execute the complete maintained suite outside Codex and visually check dashboard/project/workspace wording, progression readability and keyboard/accessibility behaviour at desktop and smaller widths. Check all three workflows, the distinction between pending human closure and completed review, skipped optional stages, abandonment, and legitimate documentation refresh/transfer after closure. No browser visual acceptance or successful full-suite result is claimed for this supplement. Previous REV-001–004, branding and FR-001 evidence is preserved. No commit, push, merge or deployment was performed.
