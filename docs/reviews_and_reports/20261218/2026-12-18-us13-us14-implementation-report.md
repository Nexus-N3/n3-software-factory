# US-13 / US-14 implementation — 18 December 2026

## Guided requests (US-13)

New engineering, documentation, repository hygiene and operational requests receive static, editable Markdown guidance. Correction requests, additional direction and requirements revisions receive their corresponding templates. Ask the Factory and simple observation editors have short prompts instead of lengthy templates. Approval rationale fields remain empty.

The existing commissioning editor changes its guidance with work type only while pristine or empty. Manager edits and restored values survive work-type changes. Every editor still submits ordinary text through its existing endpoint; headings are neither parsed nor required. Existing attachment controls, validation error preservation and one-use invocation approvals remain intact. Managers may delete sections or replace the entire request. No model invocation, dependency or template-management service was added.

For example, a new engineering request starts with `### Objective` and “Describe what you want to achieve,” followed by Context, Requirements, Constraints and exclusions, Acceptance criteria and Supporting material. Switching to documentation on a pristine request presents Purpose, Intended audience, Required content and Format. Replacing the complete text with a single ordinary sentence is supported and tested.

## Manager interface (US-14)

- **UX-01:** Polling now updates the primary execution heading from preparation to established running execution. Cancellation requests are recorded in the existing private transport evidence and projected separately from process termination. The heading can say “Cancellation requested · termination pending”; terminal outcomes continue through the existing completed/unsuccessful execution presentation. No progress estimates or automatic retries were introduced.
- **UX-02:** Readiness preserves the original eligibility checks and `available` boolean while providing separate descriptions for missing provider identity, installed compatibility, Git preparation, project write compatibility, current activity decisions and readiness for invocation approval. Provider selection no longer describes project prerequisites as provider unavailability. Unknown authenticated model availability remains unknown.
- **UX-03:** The activity action, prerequisite message and preparation preview consistently use “Review Git preparation.” Existing controller action names and authority remain unchanged.
- **UX-04:** Compatibility acceptance controls are grouped in a fieldset identifying the installed or project-specific assessment, assessment ID, time and result. Buttons say “Accept installed Codex compatibility” or “Accept project write compatibility.” The group states that acceptance authorizes neither a specialist invocation nor repository mutation. Assessment binding and separate model settings remain unchanged.
- **UX-05:** Ordinary invocation previews now expose project/branch, Git preparation, applicable native write acceptance, plan reference and revision hash, plan assurance, material findings and Manager dispositions, specialist/provider/model/reasoning and execution limit. They retain the objective, current direction, deliverables, selected corrections, reviewed scope, local validation authority and expandable reviewed commands/documents. Native repository-directory authority is explicitly distinguished from instruction-based engineering scope and OS per-file isolation. Existing decision-specific summaries for Git preparation/commit, recovery/reconciliation, review bypass, transfer and clarification remain in use. Clarification also exposes its execution settings and read-only consequence. Exact contracts stay expandable; no new approval mechanism or engineering state model was introduced.
- **UX-06:** OA-14's bounded, escaped event renderer is shared between live/latest execution and retained invocation history. Historical error descriptions and explicit/unknown native terminal classification no longer require decoding private downloads or technical JSON. Reported errors remain distinct from established execution outcomes.
- **UX-07:** OA-13's same-stage recovery preview, explicit approval and rejection reasons remain in place. The activity explains provenance, termination and unchanged-state verification, preservation of engineering decisions and the separate approval needed for another invocation. Conditional repository reconciliation is not presented as mandatory replanning for eligible unchanged failures.

An implementation preview now shows, before technical inputs, “Project preparation,” the current branch, whether Git preparation is recorded, applicable write acceptance, “Engineering readiness” with the plan reference and assurance, and “Specialist execution” with the requested settings. Supporting commands, detailed contracts and diagnostic downloads remain available without becoming routine required reading.

## Material files

- `src/engineering_harness/request_templates.py`: static request guidance.
- `src/engineering_harness/web.py`: shared template catalog and existing readiness presentation inputs.
- `src/engineering_harness/workflow.py`: readiness descriptions and cancellation-request evidence projection; execution/recovery eligibility remains enforced by existing checks.
- `src/engineering_harness/ui/templates/{project,activity,preview,settings,macros}.html`: editable guidance, readable approvals, compatibility grouping, execution/history rendering.
- `src/engineering_harness/ui/static/factory.js`: pristine-template switching and primary execution heading updates.
- `tests/test_manager_usability.py`: rendered request/approval/settings checks, unchanged approval binding, unstructured replacement, prerequisite distinctions and Node-based edit preservation.
- `tests/test_ui_refinement.py`: live heading and cancellation-request assertions in the existing polling fixture.
- `tests/test_ui_documents.py`: template catalog supplied to standalone rendered-page fixtures.

## Validation and acceptance limits

Focused commands used the existing pytest infrastructure with `NODE_BINARY=/snap/node/current/bin/node`:

- `... -m pytest -q tests/test_operational_acceptance.py tests/test_ui_refinement.py`: **88 passed**.
- `... -m pytest -q tests/test_manager_usability.py`: initial three request/approval tests passed; the expanded set is included below.
- `... -m pytest -q tests/test_manager_usability.py tests/test_ui_documents.py`: **16 passed**. These render actual server templates and inspect ordinary summaries and scoped acceptance forms; the Node fixture exercises the maintained script against local DOM stubs.
- `... -m pytest -q tests/test_manager_usability.py tests/test_execution.py -k 'readiness_distinguishes or live_fake_progress'`: **2 passed**, including a supervised trusted fake execution and cancellation.

Complete final command: `NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q` — **356 passed, 1 warning in 328.96 seconds**, no skips. This includes the OA-13 same-stage recovery and OA-14 bounded diagnostic regressions. The warning is the installed Starlette/httpx TestClient deprecation. Disposable local HTTP tests ran with approved execution outside the sandbox. The preceding full run identified availability wording assertions and standalone template fixtures missing the catalog; those were corrected before this complete successful rerun. `git diff --check` passes.

OA-13/OA-14 implementation and regression coverage are retained. The earlier OA report is located at `docs/reviews_and_reports/20261218/2026-12-18-oa13-oa14-corrections-report.md`; the root-level path in the commission had been reorganized. Existing unrelated report moves were left untouched.

Verified behavior comes from disposable repositories, rendered endpoint responses, the maintained Node DOM fixture and trusted local fake providers. No genuine model turns, live recovery, historical evidence/activity changes, csv-inspector changes, running Factory operations, commits or publication were performed. Native provider behavior, visual comfort in the Manager's actual browser and genuine engineering delivery remain operational acceptance obligations after independent verification and owner-controlled loading of the corrected Factory. Provider-supplied diagnostic omissions and existing bounded/redacted projections remain limitations; historical missing error descriptions cannot be reconstructed. No additional functionality is proposed.
