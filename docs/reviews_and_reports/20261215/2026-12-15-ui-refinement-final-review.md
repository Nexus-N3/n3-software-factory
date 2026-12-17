# N3 Software Factory — UI refinement final independent review

15 December 2026 · Focused read-only review · Local simulated implementation

## Executive assessment

**REV-001, REV-002, REV-003 and REV-004 are resolved in the reviewed implementation.** The additional approved policy, dashboard and history corrections are implemented proportionately. The original owner-supplied logo is integrated locally and included in package resources. No new execution authority or architectural component was introduced.

**Recommendation: one narrow verification correction is required before final owner acceptance.** The branding supplement introduced a legitimate header image, but an existing security test still asserts that the entire page contains no image element. This source-level incompatibility is confirmed as FR-001 below. It does not establish an unsafe-document-rendering defect, and does not justify removing the logo or weakening security coverage.

The owner reports **48 tests passed** outside the Codex sandbox. That is retained as owner-provided evidence, not an independently executed full-suite result. It cannot presently be reconciled with the supplied header and whole-page image assertion. After correcting that assertion's scope and confirming the result against the final source, the owner can complete visual acceptance and close this activity. The architecture and four corrected controller/navigation findings otherwise provide a suitable foundation for the separate restricted Codex CLI integration activity. This review does not enable or accept real execution.

## Scope and evidence

Reviewed requirements v0.6, implementation plan v0.3 including supplemental P6 requirements, the [UI refinement implementation report](2026-12-15-ui-refinement-implementation-report.md), the original conversational independent review findings REV-001–004, the [corrections report and branding supplement](2026-12-15-ui-refinement-corrections-report.md), relevant policies, source and maintained regression tests. This was a focused final review; previously accepted architecture was not reopened.

Evidence sources are distinguished throughout:

- **Owner evidence:** complete maintained suite, 48 passed; no independent execution or duration is inferred for that run.
- **Historical implementation evidence:** earlier correction test runs and packaging build recorded in the corrections report. Those results were not relabelled as results obtained during this review.
- **This review:** source/test inspection, eight focused maintained regression cases, read-only snapshot/control comparisons, archive/asset inspection, and a plain template-rendering check establishing FR-001. No browser or HTTP test execution occurred.

The supplied checkout has no accessible Git baseline. Retained local snapshots were used where available for narrow comparisons; no claim of a HEAD-based cumulative Git review is made. Application source, tests, policies and previous reports were not edited. This report is the only deliverable created by the review.

## Verification of approved findings

| Finding | Classification | Supporting evidence |
| --- | --- | --- |
| REV-001 — paused feedback and acceptance | **Resolved** | `workflow.py:417` examines `paused_from` while paused. Material feedback changes that resume destination from `ready-to-close` to `awaiting`, selects `acceptance` or `doc-review`, and leaves the activity paused. `resume()` restores the revised destination. `close()` rejects non-ready state. The UI feedback form remains available while paused; both UI and CLI call the same controller. Engineering and documentation restart/resume regressions passed independently. |
| REV-002 — transfer approval binding | **Resolved** | `_transfer()` at `workflow.py:605` binds project/kind/activity, approval version, selected accepted artifact records, owner closure reference, repository, exact changes and repository snapshot digest. UI execution recomputes and compares the binding under the controller guard. The controller re-reads state/profile after confirmation and rejects changed version, acceptance/artifact references or status. Confirmation-time mutation and identical regeneration/renewed acceptance cases passed independently. |
| REV-003 — proportionate feedback review | **Resolved** | New feedback invokes `_review_again()`; reopening to `open` does likewise. Resolved/deferred acknowledgements retain audit records and increment approval version without forcing a new review. They do not restore readiness when review is already pending and do not resolve mandatory findings. Paused/unpaused acknowledgement/reopening, preview invalidation and mandatory-finding tests passed independently. |
| REV-004 — closure revision ordering | **Resolved**, with documented legacy limits | New closure decisions retain the report path and decision timestamp. `web.py:82` orders closure reports using recorded decisions, with reason/outcome matching for legacy records, timestamp fallback where provenance is incomplete, and the authoritative current artifact as latest. Default final-state selection explicitly prefers the current closure reference. Independent projection tests passed with reverse UUID/file-time ordering and legacy metadata; the owner-provided full-suite result also covers the maintained HTTP navigation case, subject to the source/result discrepancy in FR-001. |

### Acceptance and feedback enforcement

The correction uses the existing saved pause destination rather than adding a second review-status mechanism. Administrative status changes cannot cancel a review required by a previous substantive action. The rules are explicit and understandable: new/reopened concerns affect final engineering/documentation acceptance; resolving or deferring feedback records an owner response. Substantive concerns belong in new/reopened feedback, not merely in an administrative reason field. No AI classification or additional feedback workflow exists.

`save()` continues to increment `approval_version`, and invocation requests include it in their digest. Thus even a response that does not require another acceptance run still invalidates an outstanding invocation preview. Finding decisions, mandatory blockers and report/source/process checks remain separate authorities. Operational guidance retains its accepted human-action and optional guide-review contract; this correction does not impose mandatory review on every operational observation.

### Transfer approval and evidence

The controller's binding covers every requested identity and input. Immutable artifact paths/run IDs and the owner acceptance reference distinguish renewed acceptance even when content is identical; the monotonic activity version additionally prevents a controller-mediated round trip from recreating an outstanding binding.

`request.json` is retained with existing transfer mapping/application evidence, and the decision records its digest. CLI previews expose the activity/version, artifact and acceptance paths/digests, changes and binding. UI previews expose the exact JSON inputs and use existing one-use tickets. Both interfaces retain explicit human approval and shared controller enforcement.

Existing repository locks, marked-disposable-fixture checks, allowed new Markdown destinations, protected paths, ordinary-file validation and pre-application snapshot checks remain. No transfer path to an unrestricted real repository was added.

### Closure chronology and historical evidence

Recorded report links remove UUID ordering for new closures. Historical reports are read, not rewritten. Prior revisions remain enumerated and selectable, while current closure selection follows the authoritative artifact reference.

Legacy reason matching is a reasonable compatibility fallback for existing records that never stored a report link. Repeated identical reasons or missing decisions may prevent exact historical reconstruction; file times can also change when records are copied. The report documents that limit, and the code does not manufacture decision timestamps or mutate older evidence. Current selection remains authoritative. This is a bounded historical limitation, not grounds for a migration service or new persistence layer. Exact chronology of provenance-poor old revisions is not claimed as independently established.

## Additional approved corrections

**Governance:** `policies/approval.md` and `policies/review.md` byte-match the retained pre-refinement snapshot. Only the two vocabulary changes were reverted. Process loading still hashes the actual process texts, and invocation/closure checks still reject incompatible process baselines. There is no silent historical rebaseline. Interim activities whose policy digest differs can require explicit replanning; original matching baselines remain compatible. User-facing Decision/Status labels and historical CLI aliases remain.

**Dashboard:** `attention_activities()` orders running work, blocked work, ready-to-close, human-action, awaiting-requirements and awaiting work, with recorded timestamps and identity tie-breakers. Running work uses its recorded start where present. The template renders at most 12 attention entries, displays overflow guidance and retains full-register filtering/pagination; recent activity remains five events. Source inspection confirms the bounds, and the independent deterministic-order projection test passed. Actual visual prominence remains a manual check.

**History:** the history route consumes the event aggregation already returned by `rows_and_events()`. It no longer reconstructs and sorts the same event list. Filtering and pagination operate on that result. No cache, analytics store, database or indexing service was introduced.

## Branding assessment — UI-001

**Original-asset integration is resolved; browser visual acceptance is outstanding.** `base.html` references `/assets/Nexus_icon_light_and_blue.png` for both the header image and PNG favicon. The header image has intrinsic dimensions and `alt="Nexus N3"`, alongside Software Factory text. The supplied bytes have SHA-256 `1afacf0d4e15d643a42105ef4b64baf7a298635310e443ff466338c0920891f6`, dimensions 233 × 101 and PNG RGBA colour type, matching the recorded original.

CSS scales width to 64 pixels, or 48 on smaller screens, with automatic height and no image flex shrinking. No recolouring, cropping, generated approximation or image effect was introduced. Header wrapping and the corresponding action-bar offset are narrowly related to accommodating the logo. The same small original file serves as the favicon; no derivative or external runtime fetch is needed.

The existing `ui/static/*` package-data rule includes the asset. During this review, the previously built wheel and source archive were independently inspected: both contain the byte-identical PNG, and the wheel's header and CSS byte-match the current source. No package was rebuilt or installed in this review.

Desktop/narrow-screen layout, favicon rendering, focus, contrast and screen-reader behaviour were not browser-verified. Those remain owner visual checks under UI-AC-06. FR-001 concerns the maintained test's whole-page assertion, rather than the approved logo itself.

## Confirmed outstanding defect

### FR-001 — Whole-page image assertion conflicts with the approved header logo

**Category:** regression in test compatibility. **Severity:** medium. **Disposition:** blocks a clean final verification/acceptance recommendation until narrowly corrected and reconciled with the owner test result.

**Affected source:** [tests/test_ui.py:120](../tests/test_ui.py#L120), `test_safe_render_and_interrupted_state`, and the approved image in [base.html](../src/engineering_harness/ui/templates/base.html).

The test obtains an entire rendered activity page, then asserts:

```python
assert '<img ' not in html and 'href="javascript:' not in html
```

Every activity page extends the shared base template, which now correctly renders the original logo as an `<img>` element. A plain Jinja2 render during this review confirmed one image, the approved local `brand-logo`, and confirmed that `'<img ' not in html` evaluates to **False**. Separately, the existing Markdown renderer still suppressed the supplied remote Markdown image.

If the HTTP test reaches this assertion against the current shared template, that assertion rejects the legitimate logo. This is a deterministic source/template incompatibility; an HTTP pytest failure was **not** independently observed because that fixture was deliberately not run here. The reported 48-pass owner result remains evidence, but cannot establish a clean result for this exact source/assertion combination without reconciliation.

**Impact:** the maintained suite's unsafe-content test is incompatible with the branding supplement and would stop before its later interrupted-state assertions. This does not show that user-authored images, unsafe links or scripts are being rendered.

**Smallest proposed correction, not implemented:** scope the unsafe Markdown image/link checks to the rendered document content, while separately allowing/verifying the expected local header logo. Retain the malicious-content inputs and interruption/recovery assertions. Do not remove the logo, delete the security assertion, suppress a failure, change dependencies or alter TestClient. Run the existing suite once on the final corrected source outside the restricted runner and record its actual result. No additional testing framework is necessary.

No other acceptance-blocking defect was confirmed in this focused review. No speculative improvements are proposed.

## Regression, compatibility, security and proportionality

The architecture remains FastAPI/Jinja2 with ordinary HTML/CSS, minimal JavaScript and JSON/Markdown records. The additions reuse existing controller methods, digests and evidence directories. Extracting the document projection within `web.py` supports ordinary focused testing without adding a service layer. Optional UI dependency guards preserve CLI-only installation behaviour. Test coverage is proportionate to the four concrete findings; FR-001 is the one confirmed coverage/branding mismatch.

Persistence additions are optional fields on existing version-1 records. Missing approval versions default to zero; closures without report links have a documented fallback. No record migration, evidence deletion or historical report rewrite occurs. Existing outcomes recorded under earlier defects are not retroactively corrected; owners should inspect historical activities known to have been affected rather than infer that this review reaccepted them. Existing plan binding and CLI aliases were preserved.

Read-only comparisons confirmed the Host/Origin/session/CSRF middleware AST is unchanged from the pre-correction snapshot. Exact Host/Origin checks, session capability, CSRF, bounded form parsing, restrictive CSP, same-origin referrer policy and loopback binding remain. Provider, repository, storage and process-control source files byte-match that snapshot. The real Codex backend still raises its unconditional disabled-provider error. The package and branding changes add no network, command, source-write, credential or deployment authority.

These are source/control-verification conclusions, not a new penetration test or proof of real authenticated agent isolation. The owner full-suite evidence covers the maintained boundary regressions, subject to FR-001's source/result discrepancy. Real provider authentication, restricted commands/tools/files, credential/network separation, candidate promotion and cancellation remain the next separately authorised integration acceptance work.

## Actual independent verification

From `engineering-harness`, using the existing environment without installation or downloads:

```bash
.venv/bin/python -B -m pytest -q -p no:cacheprovider \
  tests/test_ui_refinement.py::test_paused_feedback_preserves_required_acceptance \
  tests/test_ui_refinement.py::test_feedback_acknowledgement_and_reopening \
  tests/test_ui_refinement.py::test_feedback_acknowledgement_cannot_bypass_mandatory_finding \
  tests/test_ui_refinement.py::test_transfer_preview_stays_stale_after_identical_regeneration \
  tests/test_ui_documents.py
```

**Actual result: 8 passed in 5.64 seconds.** This exercised disposable simulated fixtures only; it was not the complete 48-test suite. Bytecode writing and pytest cache creation were disabled to keep the review non-mutating outside disposable test records.

Additional read-only checks:

- Compared restored policy bytes with `/tmp/n3-ui-refinement-baseline/policies/`.
- Compared the middleware AST and unchanged provider/repository/storage/process-control bytes with `/tmp/n3-ui-corrections-baseline/src/engineering_harness/`.
- Verified the original PNG hash/dimensions/colour type and inspected the existing wheel/source archives under `/tmp/n3-branding-package-65_o4fkp/source/dist`. No archive extraction, rebuild or installation was required.
- Rendered `base.html` with the existing Jinja2 loader, parsed its image attributes, and evaluated the exact whole-page image predicate from the maintained test. Result: one approved local image; whole-page image-absence predicate false. Checked `markdown('![remote](https://example.invalid/a.png)')`: no image element emitted.
- Inspected controller/UI/CLI call paths, workflow and process enforcement, document navigation, CSS bounds, package-data configuration and the relevant regression assertions.

No full-suite execution, HTTP client, browser session, socket workaround, dependency change, live backend, external asset fetch, target-repository work, commit, push, merge or deployment occurred. The implementation and tests were left unchanged.

## Remaining limitations and recommendation

1. **Acceptance-blocking verification correction:** FR-001 needs a narrowly scoped test correction and a successful owner run reconciled to the final source. REV-001–004 do not need to be reopened for that correction.
2. **Manual acceptance outstanding:** inspect the logo/favicon, desktop and smaller header layout, action-bar positioning, focus and accessibility locally. No visual acceptance is claimed here.
3. **Reasonable legacy limit:** incomplete/ambiguous closure provenance cannot guarantee exact ordering of every historical revision. Current closure selection and preservation are maintained; no invented history is introduced.
4. **Deferred dependency maintenance:** the Starlette/httpx warning remains an observation, with no new evidence of a functional dependency defect. No dependency change is required for these corrections.
5. **Separate integration boundary:** the local simulated implementation does not establish real Codex authentication or isolation. Restricted Codex CLI integration remains a distinct authorised development and acceptance activity, with the current real-provider guard retained until its own gates are satisfied.

After FR-001 is corrected and the owner completes the final regression/visual checks, recommend owner acceptance of this UI refinement activity and progression to the separately scoped restricted integration activity. No general refactor, new infrastructure or further architectural review is warranted by the evidence obtained here.
