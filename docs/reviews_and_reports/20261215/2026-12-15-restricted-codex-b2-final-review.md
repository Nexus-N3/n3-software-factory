# Restricted Codex B2 final independent review

15 December 2026 · Independent correction review · Real execution disabled

## Executive assessment

**Recommend owner acceptance of the approved B2 corrections and progression to B3 CLI/UI integration. B2-IR-001 through B2-IR-005 are resolved.** Inspection of the corrected implementation and independent execution of the maintained supported regression subset found no remaining confirmed defect materially preventing B3 integration.

This accepts the corrected offline provider/controller foundation, not native execution readiness. The public provider remains unconditionally disabled. Effective native configuration, tool inventory, authentication separation and authenticated acceptance remain outstanding gates. Full HTTP regression verification also remains outstanding.

The review retains the persistent registered working tree and repository-directory authority selected by CDX-ADR-001. No architectural decision was reopened and no B3 implementation was undertaken.

## Authority and scope

Reviewed the [implementation plan v0.2](../2026-12-15-restricted-codex-integration-implementation-plan-v0.2.md), [CDX-ADR-001](../2026-12-15-restricted-codex-integration-owner-decision.md), [B2 implementation report](2026-12-15-restricted-codex-b2-implementation-report.md), [B2 independent review](2026-12-15-restricted-codex-b2-independent-review.md) and [B2 corrections report](2026-12-15-restricted-codex-b2-corrections-report.md). The historical implementation report describes superseded interfaces/catalog entries; current source and the corrections report establish the corrected contract.

Source review concentrated on `workflow.py`, `backends.py`, `configuration.py`, `repository.py`, the execution supervisor, existing CLI/web integration points, maintained architecture/onboarding and relevant regression tests. Applicable local instructions and approval/review policies informed the review. References below are relative to the harness root.

Only this maintained report was created. Application source, tests, policies, registered targets and existing activity records were not edited. Verification used newly generated disposable `/tmp` fixtures and trusted fake processes. No dependencies were installed, native Codex process invoked, authentication inspected, live execution enabled, or commit/push/merge/deployment performed against the application or registered targets. Git commits inside disposable fixtures are existing test setup.

## Approved findings

| Finding | Final classification | Independent assessment |
| --- | --- | --- |
| B2-IR-001 — Recovery ordering | **Resolved** | Unknown termination blocks authoritative repository observation until a separately recorded owner stop statement is valid for the active run and execution evidence. |
| B2-IR-002 — Repository drift recovery | **Resolved** | Source/Git drift enters explicit, accessible, digest-bound reconciliation and fresh planning; generic resume/replan cannot bypass it. |
| B2-IR-003 — Cumulative attribution | **Resolved** | The actual initial native baseline is persisted before backend invocation and retained through failure/recovery. Later accepted inputs have separate provenance; unknown authorship remains unknown. |
| B2-IR-004 — Reasoning configuration | **Resolved** | All three configuration layers exclude `ultra`, retain `low`, `medium`, `high`, `xhigh`, `max`, and keep `medium` as default. Authority remains independent. |
| B2-IR-005 — Prompt proportionality | **Resolved** | Private approval evidence remains bound while the prompt projects specialist context. Effective prompt hash/size are approval-bound, size validation precedes approval, and deterministic no-start failures have appropriate recovery. |

### B2-IR-001

`Harness._observe_native()` returns unknown state without reading source when cleanup is unestablished. `_reconciliation_execution()` reads private execution/process evidence and rejects a live supervisor. `confirm_processes_stopped(..., reason)` records the owner's reason, timestamp, run and execution digest without observing source. `reconciliation_preview()` checks that binding before `direct_snapshot()`; changed execution evidence invalidates the statement, and changed source invalidates adoption of an earlier preview.

The maintained unknown-cleanup test independently passed: rejected preview/adoption and live-supervisor confirmation perform zero source observations; recording confirmation also performs zero; the first observation follows valid confirmation. Initial interruption recovery also passed. This is explicitly an owner statement, not fabricated independent process verification or permission to kill a stale PID. Ordinary successful fake invocations progress through existing stage approvals without an extra stop statement or reconciliation.

### B2-IR-002

`_repository_drift()` blocks without adopting the observed tree, records a between-invocation cause, increments approval version through `save()`, and invalidates plan review/binding. Reconciliation supports that cause without requiring a failed active invocation. `replan()` checks native drift itself; both resume and replan refuse pending reconciliation.

The independently passing metadata-drift regression covers detection, blocked bypass attempts, stale adoption rejection, explicit owner adoption with retained evidence, fresh planning/plan review and progression through implementation/review/acceptance to ready-to-close. The source-drift regression separately verifies direct replan rejection and protection of accepted owner input. Reconciliation requires a reason and current preview digest; it records provenance and restarts planning without resolving findings, granting acceptance, launching a stage or closing the activity.

### B2-IR-003

`_next()` persists `native_baseline` from the exact first native entry snapshot before calling the backend. Later requests reuse it; reconciliation and replan update expected state without replacing it. The original ordinary activity baseline remains separate.

Independent regressions verified persistence at backend entry; an initial failed run's `partial.py` remains a cumulative addition after reconciliation and subsequent planning/review. A later `owner.py` input is separately identified, recorded and protected, and write approval is refused while protected owner work remains. Cancellation, persisted interrupted-run recovery and initial unknown-cleanup interruption preserve the baseline. In the latter case, reconciliation reports null owner-input changes and explicitly unknown authorship; subsequent cumulative evidence still includes the initial addition. Adoption does not erase it or relabel it as proven owner work. Attribution after a known stopped observation remains subject to the accepted no-concurrent-edit assumption, not a universal author audit.

### B2-IR-004

`configuration.CATALOG`, validation and resolution consistently admit only the five retained efforts. Catalog provenance records why `ultra` is excluded. Independently passing tests reject it in factory saves, specialist saves and invocation overrides, verify `max` and the default, and exercise fieldwise invocation → specialist → factory precedence and stale settings rejection. Fixed stage contracts determine repository authority; selection cannot broaden it. Bundled support remains distinct from unknown authenticated account availability, with no silent fallback.

### B2-IR-005

`candidate_prompt()` projects the objective, specialist instructions, policies/templates, project context, prior reports, findings/selected findings, scope/protected paths, feedback/notes, tests/dependencies, requested model/effort, repository access and output contract. Repository context carries identity/digest and counts with at most 100 dirty paths. It omits full file/index/Git metadata, configuration and repeated baseline payloads. Complete private evidence remains in the request digest and persisted approved request.

`_request()` validates effective prompt size before offering executable approval and binds its SHA-256 and byte count. `_next()` reconstructs all meaningful inputs after confirmation; `_transport()` checks the effective prompt hash and limit again. Passing tests cover prompt-construction changes invalidating approval and an oversized substantive brief producing no approval callback, run record or activity mutation.

Adapter preflight records `process_started: false` before supervision. An unchanged repository after that deterministic failure permits ordinary explicit resume/fresh approval; changed or unknown state still requires reconciliation. Entering supervision replaces that evidence with unknown cleanup until termination is established. The independently passing prelaunch replacement test verifies the no-start case without a supervisor process record.

## Additional approved corrections and proportionality

**Trusted Git reads:** `git_read()` now drains both pipes using nonblocking selectors, enforcing stdout 16,000,000-byte and stderr 64,000-byte caps during collection and the existing 15-second deadline. Reads request at most one excess byte to detect overflow. Cleanup kills the ordinary Git process group when needed, bounds its wait and closes pipes. Existing controlled environment/configuration and allowed exit handling remain. Independently passing tests exercise endless stdout and stderr, timeout, normal output, allowed nonzero exit and diagnostics. This is a local byte-reader correction, not a new process framework or provider-event abstraction.

**Ignored environment discovery:** top-level exclusion pathspecs for `.venv`, `venv` and `node_modules` are supplied to Git before collecting ignored entries. The passing regression inspects arguments and returned entries, verifies relevant ignored `generated/maintained.py` remains hashed and its modification detected, and retains nested `generated/venv/source.py` as source. Ordinary tracked/unignored observation is unchanged. This establishes enumeration-result behaviour, not a syscall benchmark or general generated-output policy.

**Prompt measurement:** from this review's retained moderate-fixture request, independently recomputed values are **2,203 files, 27,579 source bytes and 8,010 prompt bytes**, with matching recorded size and SHA-256. The limit remains **2,000,000 bytes**. The maintained test also checks growth below 2,000 bytes over its small fixture, absence of private snapshots in prompt context, useful specialist/policy/template content and successful fake invocation. The corrections report's 8,000-byte measurement is implementation-stage evidence; this review measured 8,010 bytes in its own fixture. Both demonstrate proportionality without increasing the limit.

The changes reuse existing state, evidence, approval revisions, locks and recovery operations. No unnecessary infrastructure or regression was established. Repeated snapshots/serialisation/executable hashing, duplicate private evidence, full Git metadata hashing and current repository limits remain deferred as authorised. No representative large-repository throughput claim is made. General generated-output classification remains deferred; relevant ignored source must remain visible.

## B3 interface readiness

The shared contracts are sufficiently coherent for CLI/UI integration. No actual interface defect materially blocking B3 was identified.

| Interface | Corrected integration contract |
| --- | --- |
| Factory/specialist settings | `settings`, `resolve`, `save_settings(..., expected_revision)` expose validated choices, provenance and revisions. Mutating saves use the existing controller guard. |
| Invocation overrides | `CodexBackend(overrides=...)` resolves per invocation without saving defaults or changing specialist authority. Unsupported stored/override choices fail visibly. |
| Provider selection | `load_backend` and shared controller eligibility preserve simulation and the restricted provider contract. Public Codex execution is disabled; current unaccepted executable versions fail validation. |
| Approval previews | `Harness.preview`/`next` bind the complete request, including prompt identity. Drift rejection can persist a blocked state before raising; callers must present that state. Preview/controller operations that may mutate state require the existing guard. |
| Progress | `Harness.progress()` reads a projection without calling the interruption-mutating `state()` or taking the execution-held guard. Stage/role/provider/requested configuration and bounded transport timings/events/usage support presentation. |
| Cancellation | `Harness.cancel()` is independent of the run lock and validates supervisor identity. A not-yet-ready supervisor yields an explicit retryable readiness error; cancellation is not proof of terminal cleanup. |
| Repository reconciliation | Generate/present `reconciliation_preview`; adopt with `reconcile(..., preview_digest, reason)` under the guard. Source/execution changes invalidate the preview. Adoption returns to planning with fresh approvals. |
| Unknown processes | First obtain the explicit owner statement through `confirm_processes_stopped(..., reason)`, then preview source and separately approve adoption. The former inline boolean confirmation argument is superseded. Known cleanup and ordinary between-stage drift need no stop statement. |
| Failure/recovery | Blocked state, message, reconciliation flag/cause, run outcome/execution, actual changes and provenance provide sufficient controller evidence. Resume cannot clear reconciliation; deterministic unchanged no-start failure permits explicit resume. |

Existing CLI/web screens do not yet implement all these controls; that is B3 delivery scope. B3 must retain bound single-use approvals, guarded mutations and existing HTTP protections while keeping progress/cancellation available during execution. This review does not certify completed B3 screens or HTTP behaviour.

## Actual independent verification

Executed once from the harness root using the existing environment and maintained pytest infrastructure:

```bash
python -B -m pytest -q --ignore=tests/test_ui.py -k 'not offline_boundary_probe' -p no:cacheprovider --basetemp=/tmp/n3-b2-final-independent-tests
```

**Result: 89 passed, 1 deselected in 66.41 seconds.** This includes corrected execution/repository regressions and retained controller, approvals, CLI, simulated workflows and pure UI/document projection tests. The one deselected test is the offline boundary probe. The known-stalling HTTP module was excluded and not attempted. This is a supported subset result, not a full-suite or native isolation pass.

Also independently read the generated moderate request and recomputed prompt size/hash, inspected the current executable path and package manifests as files, and called the identity validator to verify rejection of 0.177.4. No Codex executable was launched. No additional testing infrastructure or dependency change was introduced.

The corrections report's **89 passed, 1 deselected in 61.92 seconds** and the earlier implementation/review runs remain their authors' evidence. The owner's successful B1 command matrix remains owner-provided evidence with its original scope; it was not rerun or relabelled as independent execution here. The obsolete exact-file investigation and general isolation investigation were not repeated.

## Remaining confirmed defects, deferred observations and native blockers

**Remaining confirmed defects in this review's scope: none.** Deferred performance/layout observations above are not new findings or conditions for these corrections' acceptance.

Static inspection and the passing guard regression confirm `CodexBackend.run()` always raises without launching a subprocess. There is no live-enable setting. Offline test subclasses enter the internal transport only with trusted fake executables.

The current executable resolves to `/home/mike/.codex/packages/standalone/releases/0.177.4-x86_64-unknown-linux-musl/bin/codex`; its manifest says 0.177.4. The retained reviewed package manifest says 0.177.1. `executable_identity()` rejects the current path with “Only reviewed Codex CLI 0.177.1 package is supported”. Accepted versions were not expanded. Neither B1 evidence nor these fake-process results establish 0.177.4 compatibility; routine upgrade acceptance remains separate integration work.

The following acceptance requirements remain:

- Effective generated native exec configuration: strict override parsing/merge semantics and managed/account/project inheritance, including hooks/MCP/apps/plugins while retaining engineering instructions.
- Actual enabled tool inventory and disabled delegation/optional capabilities; acceptance of model-facing file/patch/code-mode and other relevant unverified routes.
- Native provider authentication versus tool access and networking, including relevant synthetic private resources and `/proc`/fd/socket/alias/hardlink routes. Account model availability remains unknown. No real secret inspection is authorised here.
- After boundary acceptance and separate explicit owner authority, authenticated read-only factory-test acceptance, then a bounded direct write trial, then the genuine UI engineering workflow, each invocation independently approved (Gates 3–5).
- Full normal-runner HTTP/source regression evidence remains outstanding. This review did not retry the known-stalling tests or weaken dependencies/security to obtain a result.

## Recommendation

Accept B2-IR-001–005 as resolved and the additional approved corrections as verified within the supported offline scope. Proceed to B3 integration using the corrected shared interfaces. Keep real execution unconditionally disabled and retain all separate native/HTTP/authenticated acceptance requirements and owner approval gates. B2 acceptance does not authorise changing the guard, expanding accepted versions or invoking an authenticated agent.
