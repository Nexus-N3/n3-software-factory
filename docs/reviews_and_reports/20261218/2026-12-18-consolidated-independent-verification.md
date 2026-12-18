# Consolidated verification — OA-13, OA-14, US-13 and US-14

**Result: accept the commissioned development and resume genuine operational acceptance.** No material defect or regression was established. This verification made no implementation changes.

## Findings against the commission

| Scope | Result | Evidence and assessment |
| --- | --- | --- |
| OA-13 | Pass | The existing recovery path considers cancelled, timed-out, provider-failed and transport-failed invocations, including unchanged write-capable runs. Request digest and original approval, activity/stage identity, stopped supervisor, completed cleanup, consistent unsuccessful outcome, recorded changes/Git evidence and fresh repository equality are checked. Report hashes and reviewed process compatibility are checked. Changed or inconsistent evidence, missing approval and uncertain termination reject recovery. Explicit recovery approval preserves stage, plan, findings, reports and Git preparation; it grants no subsequent invocation. Rejected-response recovery remains covered. |
| OA-14 | Pass | Error projection retains allowlisted message/category/code and explicit classification fields with relative time and available item context. Live progress and retained execution evidence share bounded, escaped presentation. An unclassified error alone establishes neither process termination nor terminal failure. Tests distinguish continued running, completed turns, failed turns, unsuccessful exits and cancellation. Missing historical descriptions are stated as unavailable. Redaction, field/event/output bounds and private reasoning exclusions remain effective. No authentication, sandbox, permission or approval-policy configuration changes appear in the cumulative diff. |
| US-13 | Pass | Seven static templates cover engineering, correction, direction, revision, documentation, hygiene and operational requests. Editors remain ordinary free text. Rendered editors, complete replacement without Markdown headings and maintained JavaScript switching were exercised. Edited/restored content is preserved; only pristine guidance or an empty editor can be repopulated on work-type changes. Simple questions use brief prompts; rationale fields remain untemplated. Existing submissions and attachment handling are reused. |
| US-14 | Pass | UX-01: polling updates the primary heading for preparation/running/cancellation requested, while terminal outcomes remain separate. UX-02/03: readiness distinguishes provider identity, compatibility, Git preparation, project write compatibility and activity/approval prerequisites, using identifiable actions and consistent Git preparation labels. UX-04: scoped compatibility fieldsets identify their assessment and explicitly grant no invocation or repository mutation authority. UX-05: ordinary implementation summaries expose objective/direction, project/repository/branch, preparation/write acceptance, plan/assurance, material findings/dispositions, execution settings, outputs, scope and validation authority before technical JSON. Other decision types retain relevant summaries. Directory write authority is explicitly distinguished from instruction-based scope and OS per-file isolation. UX-06/07: shared history/live diagnostics and conditional same-stage recovery/reconciliation wording preserve the OA corrections and separate approval requirements. |

The changes are proportionate: static guidance, existing server templates, small JavaScript enhancements and additional projections on the existing controller/evidence paths. No new workflow, specialist role, frontend framework, dependency, automatic execution or approval subsystem was introduced. The cumulative source diff does not alter native configuration, compatibility enforcement, backend authority, policies or workflow definitions. Existing approval and lifecycle checks remain authoritative.

## Independently executed validation

All pytest commands below used `NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q` from `engineering-harness`:

1. `tests/test_manager_usability.py tests/test_operational_acceptance.py tests/test_execution.py tests/test_response_diagnostics.py tests/test_ui_refinement.py -k 'oa13 or oa14 or response or template or approval_summary or compatibility_acceptance_controls or readiness_distinguishes or javascript_polling or live_fake_progress'` — **63 passed, 98 deselected in 70.05s**.
2. `tests/test_manager_usability.py tests/test_approvals.py tests/test_ui_documents.py` — **24 passed in 12.09s**. Includes actual rendered request/approval/settings pages, unstructured request replacement, unchanged request binding, stale-input denial and terminal lifecycle presentation.
3. `tests/test_engineering_validation.py::test_shared_form_feedback_duplicate_guard_and_failure_recovery` — **1 passed in 0.04s**. Exercises the maintained JavaScript submission/attachment and error-preservation path.

These runs used disposable local repositories and trusted fake executables only. The maintained Node DOM checks ran, rather than being skipped, including template switching and live execution/error/cancellation presentation.

An additional temporary read-only probe rendered production approval templates through the existing endpoints for planning, plan review, implementation, documentation and operational guidance. It inspected the ordinary text before “Exact approval inputs,” confirming requested settings/limits, project context, plan assurance and the scope/isolation explanation where applicable. These were real rendered HTML responses, not source-only assertions; no full-browser visual or genuine-provider claim is made.

Reviewed both dated implementation reports and the retained complete-suite log: **356 passed, one Starlette/httpx deprecation warning, no skips, in 328.96s**. That is the previously reported complete run, not a second independently executed full suite. Focused checks found no concern justifying its complete repetition. `git diff --check` passes.

## Actual pending-22 eligibility

The production recovery-preview method was exercised read-only against the retained `factory-acceptance / engineering / csv-inspector` records. A read-only Harness instance avoided constructor filesystem writes and prohibited state saves; the activity was confirmed blocked before inspection. No recovery method was called.

**Pending-22 is eligible at inspection time for recovery of implementation.** The preview verified its approved request/provenance, `provider-or-transport` / `cancelled` outcome, null engineering outcome, completed cleanup, stopped supervisor and unchanged recorded/current repository state. Branch remains `factory/csv-inspector`. The reviewed plan, resolved PR-001 and PR-002 and Git preparation remain recorded. Every live activity/evidence file hash was identical before and after the probe.

The original +39.969s native error description was not retained. Its cause remains unknown; this historical limitation is not a defect in the correction and the approval warning is not established as its cause.

## Operational acceptance and recommendation

**Recommend Manager acceptance of OA-13, OA-14, US-13 and US-14. No further development is required on the evidence established here.**

After owner-controlled loading of the corrected Factory, the Manager should request a fresh **Review recovery of current stage** preview for csv-inspector, review its evidence/effect, provide a rationale and explicitly approve **Authorise recovery of current stage**. Recovery preserves implementation readiness; it does not launch software work. Complete any installed/project compatibility or preparation prerequisite actually identified by current readiness, then separately preview and approve the new implementation invocation.

Genuine implementation, useful engineering deliverables and their acceptance remain to be demonstrated operationally. Real-provider error reporting depends on information the provider supplies. Browser operation in the Manager's actual session remains part of operational acceptance; local rendered-page and DOM tests are not a live-browser walkthrough.

Only this verification report was added. Source, tests, policies, templates, pre-existing report moves, live activity/evidence and the target repository were left unchanged. No genuine specialist invocation, recovery execution, Factory process operation, staging, commit or publication was performed.
