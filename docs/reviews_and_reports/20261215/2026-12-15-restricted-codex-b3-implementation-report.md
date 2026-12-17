# Restricted Codex B3 implementation report

15 December 2026 · CLI/UI integration · Real execution disabled

## 1. Executive implementation summary

B3 connects the corrected B2 provider, configuration, progress, cancellation and
recovery contracts to the maintained CLI and UI. The registered persistent working
tree remains authoritative. Branding, dashboard/project navigation, horizontal
workflow progression, persistent action bar, central document viewer, findings,
feedback, revision selection, collapsed history and terminal lifecycle presentation
are retained. New controls extend those components; no application redesign or
alternative execution architecture was introduced.

Simulation remains the available execution mode. The public Codex guard is
unchanged and unconditional. Even compatible/eligible Codex inspection creates no
executable UI ticket; CLI real execution is refused before executable approval.
No live-enable option, authenticated agent call, registered-target modification,
source promotion, dependency/service change, host security change, application
commit, push, merge or deployment occurred. Tests use new disposable repositories
and trusted fake executables only; fixture Git commits are existing test setup.

Reviewed AGENTS.md, requirements v0.6, initial implementation plan, six policies,
restricted integration plan v0.2, CDX-ADR-001, B2 implementation/independent review/
corrections/final review, UI refinement requirements and reports/corrections, and
maintained CLI/UI/controller code. Accepted architecture and historical reports
and activity records are preserved. This report is implementation evidence, not
an independent B3 review, full HTTP acceptance or native execution acceptance.

## 2. B3-001 through B3-006 coverage

| Requirement | Implemented coverage |
| --- | --- |
| B3-001 | Accessible Settings form and CLI show/set; factory and optional specialist fields; explicit inheritance; effective values/provenance; expected-revision save; unsupported/stale errors. Uses the existing backend catalog without another frontend catalog. |
| B3-002 | Provider and invocation overrides in existing next-action controls/CLI; shared request/digest; exact provider/override ticket payload; preview replacement and configuration staleness protection; readiness inspection; no executable Codex approval. |
| B3-003 | Shared read-only progress, local polling/watch, stage/specialist/provider/requested configuration/timing/state/projected events/usage, exact-run cancellation, explicit supervisor-not-ready errors and terminal evidence. |
| B3-004 | Shared stored invocation history, requested versus actual configuration, timings/usage, transport/controller/engineering outcomes, structured results/findings, actual/cumulative changes, source hashes and available diffs. Allowlisted evidence opens in the existing viewer. Full approval/configuration stays expandable. |
| B3-005 | Ordinary success retains stage approval; deterministic unchanged no-start failure retains resume/fresh approval; pending reconciliation hides resume/replan; known drift goes directly to bound adoption; unknown termination requires a separate bound stop statement before source inspection and separate adoption approval. |
| B3-006 | Settings, provider/overrides, previews, progress/watch, cancellation, terminal summaries, readiness, history, reconcile preview/adoption and confirm-stopped reuse the same controller. Existing simulated command forms and `--backend` remain supported. |

## 3. UI and CLI changes

Settings shows factory defaults and each specialist's effective model/effort with
per-field provenance. Each specialist field can independently inherit. Save sends
the displayed revision under the controller guard. The original catalog retains
`gpt-6.1-sol`, initial `medium`, and admitted efforts `low`, `medium`, `high`,
`xhigh`, `max`; `ultra` is excluded. Bundled support is distinguished from unknown
authenticated account availability. Invalid stored settings fail visibly; no
migration or substitution is performed.

The next-action bar has provider selection and a bounded expandable invocation
configuration control. Existing action/report/findings decisions remain primary.
Readiness and terminal execution details are collapsed. Engineering reports retain
their default selection; collapsed execution-document navigation opens escaped
stored evidence in the central viewer. Existing document revision, safe Markdown,
findings/feedback and terminal-state behaviour remain.

CLI adds `settings show|set`, `--provider` (alias of `--backend`), `--model`,
`--reasoning`, and activity/docs/ops `readiness`, `progress [--watch]`, `cancel
--run`, `history`, `reconcile`, `confirm-stopped`. Execution still requires the
existing interactive approval; recovery requires its own explicit decisions.

## 4. Configuration and approval integrity

Simulation now resolves the same validated invocation → specialist → factory
hierarchy as native requests. This records requested preferences without claiming
that simulation invokes a model. Overrides do not save defaults. Legacy non-null
project settings require explicit reconciliation into the supported hierarchy.

The shared approval request/digest includes effective selection, provenance,
settings revision/digest, catalog evidence, invocation overrides and actual
repository authority. Native executable/configuration/resource/schema/prompt
bindings are retained. The preview presents objective, stage/specialist, provider,
requested configuration, repository, authority, engineering scope, selected
findings, verification resources and bounds. Repository-directory write authority
is explicitly distinct from approved engineering scope.

The existing single-use ticket stores the selected provider/overrides; approval
form fields cannot replace them. The worker reconstructs the backend with exactly
that payload, then calls the existing digest-rechecking `next`. A new run preview
invalidates older run tickets, including when its new configuration fails
validation/readiness. Settings revision changes invalidate the shared digest.
No second invocation-preview or approval mechanism was introduced.

Restricted Codex requests can be inspected only when controller preflight succeeds.
Ineligible repositories and incompatible executables fail through the controller.
Readiness explains the unconditional guard and outstanding acceptance regardless
of those checks. No executable real-provider ticket is issued even with a trusted
compatible fake package. The public provider guard remains the final refusal.

## 5. Execution monitoring and cancellation

`Harness.progress` remains read-only and never calls interruption-mutating
`state()`. It adds start/finish from existing events, terminal simulation summaries
and cancellation capability to existing projected transport state. Progress GET
and cancellation POST avoid the guard held by execution; all other mutations
retain existing guarding. The UI polls locally every 1.5 seconds and shows recent
projected event types; CLI can poll once or watch. Initial worker-start windows use
the existing refresh mechanism. No percentage estimate or fabricated zero usage
is shown; absent usage/actual model/actual effort remain unknown.

Cancellation requires the displayed invocation identity in addition to existing
HTTP session/Origin/CSRF protections. The controller rejects changed invocation
identity and not-yet-ready supervision. Its existing supervisor validates process
identity before signalling. The response states that cancellation was requested,
not that processes terminated. Actual terminal outcome/cleanup/reconciliation
requirements remain authoritative. Simulation offers no cancellable supervisor.
Trusted fake supervision verifies actual cancellation and cleanup, including the
retained descendant-cleanup tests; no genuine Codex process was started.

## 6. Recovery interface implementation

Ordinary successful stages retain the existing fresh next-stage approval. The B2
unchanged deterministic no-start contract retains explicit resume and approval.
Failed runs, cancellation, interruption, unknown state and between-stage drift
retain their recorded reason and evidence. Generic resume/replan cannot clear
required reconciliation, and the UI omits those controls while it is pending.

`recovery_readiness` reads private process/evidence records only. Known cleanup or
between-stage drift offers the existing reconciliation preview directly. Unknown
termination explains that source inspection is not permitted yet and requires the
owner's explicit `STOPPED` statement and reason. Both presentation layers bind
that statement to the displayed run and execution digest through optional expected
values on `confirm_processes_stopped`. A live supervisor or changed evidence
rejects the applicable action without source inspection.

Only after known/confirmed termination does `reconciliation_preview` observe the
repository. Its preview shows cause, observed and cumulative changes and attribution;
complete repository evidence stays expandable. Adoption uses the existing UI ticket
and shared reconciliation digest, explicit `APPROVE` and a separate owner reason.
CLI also requires the inspected preview digest. Source/execution changes invalidate
adoption. Reconciliation records provenance and returns to planning with existing
independent review and approval requirements. No automatic source rollback,
restoration, reset, stash, repair or acceptance occurs.

## 7. Actual verification commands and results

Commands ran from `engineering-harness` using the prepared environment and
maintained pytest infrastructure, without downloads or dependency/security changes.

| Command | Actual result |
| --- | --- |
| `python -m compileall -q src` | Passed during implementation. |
| `python -B -m pytest -q tests/test_cli.py tests/test_approvals.py tests/test_ui_refinement.py tests/test_ui_documents.py -p no:cacheprovider` | Initial 24 passed / 9 failed: terminal template fixtures lacked new context. Fixture context was updated; lifecycle assertions retained. |
| `python -B -m pytest -q tests/test_ui_documents.py tests/test_ui_refinement.py -p no:cacheprovider --tb=short` | 25 passed in 12.47s after correction and initial B3 cases. |
| `timeout 20s python -B -m pytest -q tests/test_ui.py -x -p no:cacheprovider` | Exit 124 after 20 seconds, no output; HTTP TestClient startup remains blocked/stalled in this runner. No full HTTP result is claimed. |
| `python -B -m pytest -q tests/test_execution.py -k b3 tests/test_cli.py tests/test_ui_refinement.py tests/test_ui_documents.py -p no:cacheprovider --tb=short` | Intermediate 7 passed / 66 deselected in 3.58s. `-k b3` applies to every listed module. |
| `python -B -m pytest -q --ignore=tests/test_ui.py -k 'not offline_boundary_probe' -p no:cacheprovider --tb=short` | Intermediate 96 passed / 1 deselected in 66.61s. |
| `python -B -m pytest -q tests/test_execution.py tests/test_cli.py tests/test_ui_refinement.py tests/test_ui_documents.py -k b3 -p no:cacheprovider --tb=short` | Expanded recovery binding: 8 passed / 66 deselected in 3.73s. |
| Supported suite after additional CLI recovery and active-supervisor integration cases | 98 passed / 1 deselected in 70.38s. |
| Final supported suite including shared elapsed-duration projection, command below | **98 passed / 1 deselected in 68.03s.** |
| `python -B -m compileall -q src tests` | Passed on final source/tests. |
| `node --check src/engineering_harness/ui/static/factory.js` | Optional check unavailable: host Snap confinement refused startup (`snap-confine has elevated permissions and is not confined but should be`). No JavaScript execution/syntax-pass claim; no host settings changed. |
| Changed application/templates/maintained-docs whitespace inspection | No trailing whitespace found. |

```bash
python -B -m pytest -q --ignore=tests/test_ui.py -k 'not offline_boundary_probe' -p no:cacheprovider --tb=short
```

Coverage includes defaults/inheritance/overrides and stale/unsupported settings;
exact worker configuration and ticket replay/configuration invalidation; disabled
provider/eligibility; progress and cancellation identity/readiness/outcome;
allowlisted evidence navigation; known drift and separate unknown-process ordering;
changed source/execution evidence; blocked recovery bypasses; terminal lifecycle;
retained simulated engineering/documentation/operational flows and B2 trusted fake
transport/repository regressions.

The existing 40-field HTTP form limit is retained; the Settings form needs 22
fields for the nine maintained specialist roles.

Endpoint/worker/template tests call maintained route functions directly to verify
presentation integration without TestClient. They do **not** exercise HTTP
middleware or replace full HTTP security verification. A maintained HTTP case adds
Settings, progress, cancellation and invalid-provider/configuration checks to the
existing Host/Origin/session/CSRF/security suite, but that module could not run here.
The offline boundary probe was deliberately deselected; successful B1 probes and
obsolete exact-file investigations were not repeated.

Owner normal-terminal command remains `python -m pytest -q` with the already
provisioned dependencies/security settings. Browser layout, keyboard/focus and
visual acceptance also remain manual checks. This checkout lacks usable Git
metadata; `git status --short` reported “not a git repository”. No application
Git diff or clean-checkout claim is made.

## 8. Changed files

- `src/engineering_harness/backends.py`: shared provider loader accepts overrides; simulation retains them; unknown providers fail explicitly.
- `src/engineering_harness/workflow.py`: shared settings/readiness/history projections, simulation configuration binding, progress timing/terminal projection, expected-run cancellation and expected-run/execution stop confirmation.
- `src/engineering_harness/cli.py`: proportionate settings/configuration/monitoring/recovery commands and previews/terminal summaries.
- `src/engineering_harness/web.py`: guarded settings/recovery routes, bound ticket payload and worker, read-only progress/cancellation, evidence navigation.
- `src/engineering_harness/ui/templates/settings.html`, `preview.html`, `activity.html`: extend maintained configuration, approval, monitoring, recovery and evidence controls.
- `src/engineering_harness/ui/static/factory.js`, `factory.css`: local polling and bounded controls using existing design.
- `tests/conftest.py`: direct endpoint helper with explicit HTTP-coverage limitation.
- `tests/test_cli.py`, `test_execution.py`, `test_ui_refinement.py`: focused configuration/worker/monitoring/recovery/evidence cases.
- `tests/test_ui_documents.py`: supply new presentation context while retaining terminal lifecycle assertions.
- `tests/test_ui.py`: additional normal-terminal HTTP regression case.
- `README.md`, `docs/onboarding.md`, `docs/ui-onboarding.md`, `docs/architecture.md`: maintained usage and integration boundaries.
- This implementation report.

The reviewed model catalog, unconditional public live guard, process definitions,
policies, dependencies, original branding asset and historical reports are unchanged.

## 9. Updated CLI usage and UI onboarding

See [CLI onboarding](../onboarding.md#b3-cli-configuration-monitoring-and-recovery)
and [UI onboarding](../ui-onboarding.md#b3-settings-invocations-and-recovery).
They cover revision-aware settings, independent inheritance, invocation overrides,
provider inspection, approvals, progress/watch, exact-run cancellation, unknown
usage, evidence viewing, deterministic failure resume, repository preview/adoption
and the separate unknown-process statement. Readiness is available without agent
authentication; no setup instruction enables execution.

## 10. Outstanding native integration acceptance

The installed 0.177.4 versus reviewed 0.177.1 issue remains visible. Accepted versions
were not expanded. Bundled model support is not authenticated availability.
Outstanding separate acceptance remains:

1. Effective native exec configuration and managed/account/project inheritance.
2. Actual enabled tool inventory and disabled delegation/optional capabilities.
3. Provider authentication versus agent access/network separation.
4. Remaining native boundary verification, without repeating accepted B1 probes.
5. Authenticated account model availability and CLI version compatibility.
6. Separately approved first authenticated read-only invocation.
7. Separately approved first direct repository-write invocation.
8. Complete genuine engineering workflow and owner acceptance.

B3 offline tests establish none of these native/authenticated outcomes. Full
normal-terminal HTTP/source verification and browser checks remain separate as
recorded above. No general isolation investigation was undertaken.

## 11. Manual owner verification checklist

- Run `python -m pytest -q` in the normal prepared terminal; retain full HTTP/security and source results separately from this supported subset.
- In a **new disposable fixture/workspace**, verify existing branding/dashboard/project navigation, horizontal stages, sticky action bar, central reports, findings, feedback, revision selection and collapsed history on desktop and narrow screens, using keyboard navigation.
- Save factory/specialist settings, independently inherit each field, verify effective provenance, and reject a stale settings form/invalid effort without substitution.
- Preview a simulated invocation with an override; inspect objective/authority/scope/resources/limits; obtain a new preview after changing configuration; approve once and confirm exact recorded selection with saved defaults unchanged.
- Inspect Codex readiness; confirm eligibility/version/acceptance explanations and absence of an executable real-provider approval. Do not remove the guard or perform authenticated trials.
- Complete simulated engineering with finding decisions/corrections/acceptance, documentation with revision/transfer where desired, and context-only operational assistance; separately verify closed and abandoned presentation without claiming genuine engineering/operational execution.
- Inspect execution summaries/evidence, unknown actual metadata/usage, source hashes, observed/cumulative changes and available diffs in the central viewer; confirm reports/decisions remain primary and technical inputs expandable.
- With maintained trusted fake tests, verify progress/cancellation under the held guard, wrong invocation rejection, supervisor-not-ready error and requested-versus-terminal cancellation outcomes.
- Verify ordinary no-start resume; known drift reconciliation without a stop step; unknown termination blocking source inspection; separate bound `STOPPED` statement followed by separately approved repository adoption; changed evidence/source rejecting stale actions; return to planning/review with no source repair.

Stop after B3 implementation and supported verification. Independent B3 review,
owner full HTTP/browser verification and separately authorised native acceptance
remain subsequent work.
