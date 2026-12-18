# Final operational acceptance corrections

17 December 2026 · `engineering-harness` · IR-OA-001–004

## Governing instructions

This development session is governed by the session's system/developer instructions, the Manager's current corrective commission and applicable repository AGENTS.md. Inspection of this repository and its ancestor directories found only `engineering-harness/AGENTS.md`; no ancestor override or nested AGENTS.md was found. The Factory's internal `agents/`, `policies/`, templates, workflow definitions, prompts and stored evidence are application content, not an assignment of this development session to a Factory specialist role.

AGENTS.md previously required reading historical requirements, the implementation plan and internal policies without explicitly stating that boundary. Its existing operational restrictions were clear. One paragraph now identifies those documents as product context and makes the development/specialist distinction explicit. Current authorized Manager direction governs over superseded planning details. No policy framework or duplicated specialist rules was added. This resolves a genuine ambiguity; there is no evidence establishing that it caused earlier behaviour.

The earlier implementation and independent review reports remain unchanged. The Manager's latest decision intentionally supersedes the independent review's proposed capacity expiry/session-monitoring requirements.

## Corrections delivered

| Finding | Actual correction |
| --- | --- |
| IR-OA-001 | Capacity is presented as the **last successful status check**, with the checked time, provider percentages, reset times and restrictions. Settings identifies five-hour and weekly windows where supplied, while retaining other supplied windows. The global link and manual action use account-status wording. Failed checks explicitly report an unsuccessful attempt, clear percentages and retain the historical last-success time. |
| IR-OA-002 | Existing finding decisions now support **Accept risk or tradeoff**, plus explicit acknowledgement of blocking implications on rejection/deferral. A rationale is mandatory for dispositions that permit progression. Original findings stay open, with their evidence, recommendations and decision history; their presentation distinguishes Manager disposition from independent resolution. Consistent finding gates recognize these dispositions without changing controller security checks. |
| IR-OA-003 | Server-rendered and polled events carry the same small event identity: type, item ID and elapsed timestamp. Polling reuses existing nodes, preserving expanded/collapsed output and avoiding replacement of unchanged lists. New events remain chronological, with the existing 40-entry display bound. Duplicate keys consume distinct existing nodes rather than collapsing events. Text rendering, output bounds, redaction, command metadata and cancellation remain intact. |
| IR-OA-004 | The small persisted capacity projection is validated before presentation: status, bounded window list, percentages, window metadata, flags and timestamps. Missing, malformed, invalid or unreadable saved data becomes unavailable without breaking ordinary pages. An explicit successful check replaces invalid saved data. Refresh retains the original no-turn RPC and account-consistency protections. |

Capacity remains deliberately manual. There is **no expiry policy, background refresh, account/session monitoring, persistent account identity, automatic identity invalidation, new authentication, prediction or token estimate**. Ordinary page rendering makes no provider call. An older successful result remains a result from the displayed check time; this is the accepted product design, not an outstanding freshness defect. On failure, this implementation removes old percentages rather than retaining a second historical capacity projection.

## Manager disposition semantics

The implementation adds one decision value, `accept-risk`, and one boolean, `blocking_addressed`, to existing finding/decision records. It adds no stored finding status, risk taxonomy, role or review stage.

| Manager action | Meaning and effect |
| --- | --- |
| Approve correction | The finding remains subject to correction and verification. It cannot acknowledge away its blocking implications. |
| Reject finding | Records disagreement. To permit progression for a material finding, the Manager also acknowledges that the rationale addresses its blocking implications within the current outcome and authority. Rejection alone does not waive it. |
| Defer finding | Generic deferral remains blocking for material findings, even with an ordinary reason. Explicit acknowledgement plus a rationale accepting the limitation/consequence can permit progression. |
| Accept risk or tradeoff | Explicitly accepts consequences within current authority; requires a rationale and records the blocking implication as addressed. This does not claim correction or independent verification. |

For example, the Manager can reject unnecessary infrastructure and explicitly address the alleged blocking consequence, or accept a documented compatibility limitation for this release. An approved functional correction still blocks. Merely deferring a genuine defect does not clear it. A disposition claiming permission to ignore repository drift still fails the existing integrity checks.

The UI reuses the finding-decision form, with one acknowledgement checkbox for rejection/deferral. CLI equivalents use `--decision accept-risk --reason ...`, or `--decision reject|defer --addresses-blocking --reason ...`. There is no automated interpretation of whether a rationale is persuasive; that engineering decision belongs to the Manager. Material changes to outcome, architecture or authority continue through the existing revision/approval mechanisms.

Earlier rejected/deferred findings are not retroactively waived. Their missing acknowledgement defaults to false. The same decision can be explicitly supplemented with a new rationale/acknowledgement while preserving the previous record. Reversing a disposition after plan acceptance invalidates that acceptance and requires explicit plan acceptance/review again, rather than automatically demanding another planning cycle.

After a changes-required plan review proposes planning, addressing all blocking plan findings makes the same plan available at plan review for explicit acceptance or another review. Replanning or a replacing engineering run prevents resurrecting that plan; a separately approved read-only clarification does not replace it. This decision transition launches nothing. Plan acceptance, Git preparation and implementation invocation remain separate approvals. Manager-disposed findings and rationale remain in subsequent specialist context and reports; no resolution run is fabricated.

## Files and policy consistency

| Files changed in this final activity | Purpose |
| --- | --- |
| `AGENTS.md` | Clarify repository development instructions versus specialist application content. |
| `src/engineering_harness/capacity.py` | Manual-check wording, bounded projection validation, advisory read failure handling and defensive native response shape checks. |
| `src/engineering_harness/workflow.py` | Shared disposition eligibility, retained decision evidence, plan reapproval and same-plan return after a disputed review. |
| `src/engineering_harness/cli.py`, `web.py` | Pass the new decision/acknowledgement through existing controller actions. |
| `ui/templates/activity.html` | Existing finding form, decision labels and explicit non-resolution presentation. |
| `ui/templates/base.html`, `settings.html` | Last-check semantics, manual action, timestamps and provider window labels. |
| `ui/templates/macros.html`, `ui/static/factory.js` | Matching event identities and bounded DOM reuse during polling. |
| `policies/approval.md`, `policies/review.md` | Recognize meaningful Manager dispositions, accepted tradeoffs and actual security restrictions. Recommendations do not become requirements; rejected requirements need new material evidence before being reintroduced. |
| `docs/ui-onboarding.md` | Document the actual decisions, status checks and unchanged recovery route. |
| `tests/test_operational_acceptance.py`, `tests/test_ui_refinement.py` | Extend existing disposable-fixture and Node DOM/timer regressions. |
| This report | Consolidated correction and validation evidence. |

`ui/` paths above are under `src/engineering_harness/`. Existing shared scope/testing/engineering policies and role instructions already cover portable validation, current direction and ordinary refinements; they were retained. No repetitive changes to every specialist prompt were necessary. Shared policies are already included in specialist context by the native prompt builder. Existing prior OA corrections were preserved, including idempotent resolutions, response rejection, same-stage recovery and separate Git/execution authority.

## Validation

All specialist executions in tests use scripted or trusted fake providers against disposable local repositories. No genuine specialist invocation or authenticated capacity retrieval was commissioned in this activity.

```bash
NODE_BINARY=/snap/node/current/bin/node PYTHONDONTWRITEBYTECODE=1 \
  .venv/bin/python -m pytest -q -p no:cacheprovider \
  tests/test_operational_acceptance.py \
  tests/test_ui_refinement.py::test_b3_javascript_polling_metadata_and_lifecycle \
  tests/test_approvals.py tests/test_workflow.py
```

**56 passed in 54.30 seconds.** This includes explicit rejection, accepted tradeoffs and deferral consequences; generic/approved blockers; preservation of findings/reports/history; plan reapproval; repository/reconciliation/pending-Git restrictions; native Git/write-compatibility gates; CLI/UI decisions; malformed cache replacement; and rendering without diagnostic calls. The maintained JavaScript test verifies open and closed state across repeated/new events, initial server numeric spelling, bounded retention, literal output text, failed polls and terminal transitions. Existing event projection/redaction tests remain.

A final condition adjustment excludes read-only clarification from plan replacement. The focused command:

```bash
NODE_BINARY=/snap/node/current/bin/node PYTHONDONTWRITEBYTECODE=1 \
  .venv/bin/python -m pytest -q -p no:cacheprovider \
  tests/test_operational_acceptance.py \
  -k 'manager_disposition_retains or materially_revised'
```

returned **4 passed, 37 deselected in 7.16 seconds**, including clarification and material-revision boundaries.

An initial focused run passed 60 tests. During new regression development, a run passed 39 and failed one new assertion that assumed the wrong example fixture text; the assertion now compares against the actual starting bytes. No product test was weakened. An intermediate full run was deliberately interrupted after 181 passing tests to include the final clarification condition; it is not claimed as a complete result.

Final complete suite, outside the sandbox because the earlier independent review established that restricted HTTP testing stalls:

```bash
NODE_BINARY=/snap/node/current/bin/node PYTHONDONTWRITEBYTECODE=1 \
  .venv/bin/python -m pytest -q -p no:cacheprovider \
  --basetemp=/tmp/oa-final-corrections-complete
```

**320 passed, 1 warning in 282.06 seconds (4:42), exit 0. No skipped tests.** The warning is the existing Starlette TestClient/httpx deprecation. The complete run includes the final clarification condition, all 18 added regression cases and the preserved engineering, documentation, operational-guidance, hygiene, response-validation, recovery and authority checks.

`git diff --check` passes. No dependencies or new test infrastructure were added. There are no tests for the expressly excluded expiry/monitoring mechanisms.

## Security, compatibility and operational handover

Native diagnostic methods, existing authentication reuse and within-refresh identity consistency checks remain. No account IDs or credentials are persisted in the capacity projection. Diagnostic calls cannot commission model turns. No source changes were made to native role configuration, compatibility enforcement, the execution supervisor, protected paths, repository observations or response recovery. Disposition only changes engineering-finding eligibility; it does not waive termination, integrity, compatibility, filesystem, repository authority, Git or external-operation restrictions. Existing bound plan/invocation approvals continue to include the relevant findings and decisions.

Policy changes alter process fingerprints, so old process-bound approvals cannot silently stand for the corrected process. The cumulative earlier OA native changes still require the planned compatibility reassessment/acceptance when the Manager loads the corrected application. No automatic migration or rewriting of activities was performed.

The previously established **csv-inspector same-stage recovery procedure remains applicable**: final independent verification, Manager-controlled reload, applicable compatibility reassessment, fresh unchanged-stage recovery preview, explicit recovery approval, then separately approved independent plan review. Keep PR-001's original resolution and verify PR-002's already-approved correction against the reconciled plan. No new disposition was applied to live PR-002. New drift or termination uncertainty must still fail recovery eligibility. Historical-response replay remains outside scope.

Remaining unverified behaviour is genuine operational acceptance: the browser walkthrough, current authenticated account status, native command-stream ergonomics, actual recovery, and specialist engineering competence/delivery. Fixture results do not establish those outcomes. The Manager's intentional manual status semantics are accepted, not a missing capability.

The corrected tree is available for focused final independent verification. No live Factory record, historical execution evidence or csv-inspector target file was modified; no running application was stopped/restarted/replaced. No live recovery, genuine specialist turn, push, merge, publication or deployment was performed, and the Factory working tree was not staged or committed. Git mutations in verification were confined to disposable test fixtures. All 38 earlier reports were confirmed unchanged.
