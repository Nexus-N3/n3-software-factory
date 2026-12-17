# Restricted Codex B3 independent implementation review

15 December 2026 · Independent integration review · Real execution disabled

## 1. Executive assessment

**Recommend focused corrections before B3 acceptance.** The CLI and UI substantially expose the accepted B2 configuration, approval, monitoring, evidence and recovery mechanisms through the shared controller. Independent maintained verification passed **98 tests, with 1 deselected**. Two confirmed integration defects remain:

- **B3-IR-001 — High:** CLI activity status inspects repository source while unknown termination still requires a separately bound owner stop statement.
- **B3-IR-002 — Medium:** JavaScript polling removes available reported model/reasoning metadata from the live display.

Neither finding requires architectural changes. The accepted persistent registered working tree, fixed specialist authority, single-stage approvals and explicit recovery remain appropriate. No additional framework, monitoring service or approval workflow is justified.

This is offline integration assurance, not full HTTP/browser acceptance or native execution acceptance. Real Codex execution remains unconditionally disabled.

## 2. Scope and review inputs

Reviewed `AGENTS.md`, requirements v0.6, the initial implementation plan including P6, root policies, [restricted integration plan v0.2](2026-12-15-restricted-codex-integration-implementation-plan-v0.2.md), [CDX-ADR-001](2026-12-15-restricted-codex-integration-owner-decision.md), [B2 final independent review](2026-12-15-restricted-codex-b2-final-review.md), the B3-001–006 requirements in the review brief, and the [B3 implementation report](2026-12-15-restricted-codex-b3-implementation-report.md). Existing UI requirements and accepted corrections were traced through the UI refinement implementation, corrections and final review reports, including the FR-001 and terminal-state supplements.

Inspected current configuration, provider, controller, supervisor, CLI, web routes, templates, JavaScript, styling and maintained tests. Corrected B2 interfaces were treated as the accepted foundation; native architecture and successful B1 probes were not reopened.

Only this report was created in the maintained checkout. Verification used disposable `/tmp` fixtures and the existing trusted fake executable infrastructure. Application source, tests, policies, registered targets and existing activity records were not changed. No dependencies, authentication, real Codex invocation, native acceptance, application commit, push, merge or deployment were undertaken. Fixture Git history is existing test preparation.

The supplied directory has no accessible Git baseline: `git status --short` returned “not a git repository”. This is a review of supplied current source and its contracts, without a HEAD-based change attribution claim.

## 3. B3 compliance

| Requirement | Assessment |
| --- | --- |
| **B3-001 — Configuration** | Satisfied within verified offline scope. Factory defaults, independent specialist inheritance, provenance, revision checks and unsupported-choice rejection use the backend catalog. |
| **B3-002 — Invocation and approval** | Satisfied within verified offline scope. Provider/overrides bind to the existing single-use ticket and shared request digest; workers use the stored payload; saved defaults remain unchanged. Codex inspection creates no executable approval. |
| **B3-003 — Monitoring and cancellation** | Substantially satisfied; **B3-IR-002 requires correction**. Read-only polling and exact-run cancellation remain available under the execution guard. Requested and reported configuration exist in the controller response, but the live browser projection drops the latter. |
| **B3-004 — History and evidence** | Satisfied within verified offline scope. Stored summaries, requested/actual metadata, available usage, changes and approval evidence remain associated with invocation IDs; authorised evidence enters the existing viewer. |
| **B3-005 — Failure and recovery** | Shared recovery and UI ordering are sound in tested cases; **B3-IR-001 requires correction** for the CLI status path. Known cleanup/drift avoid unnecessary stop confirmation; unknown cleanup uses separate stop and adoption decisions. |
| **B3-006 — CLI parity** | Commands use shared controller mechanisms and preserve simulation and interactive approval. Recovery parity is incomplete because status bypasses the required inspection ordering. |

## 4. Configuration and approval integrity

[`configuration.py`](../../src/engineering_harness/configuration.py) defines the sole catalog: `gpt-6.1-sol`, efforts `low`, `medium`, `high`, `xhigh`, `max`, with factory default `medium`. `ultra` remains excluded. Both presentation layers obtain choices from `Harness.execution_settings()`. Each field resolves invocation → specialist → factory independently, with settings revision/digest and provenance. Invalid stored settings and invocation choices fail visibly; no silent substitution was found. Non-null legacy project preferences require explicit reconciliation.

Settings saves compare the displayed expected revision under the existing guard. A stale save fails. Invocation overrides remain transient. The shared `_request()` digest binds provider, overrides, resolved selection, settings/catalog evidence, activity/process inputs and repository state. Native request bindings additionally retain executable, permission/configuration/resource, schema and prompt evidence. Repository authority and approved engineering scope are presented separately.

In [`web.py`](../../src/engineering_harness/web.py), a run ticket retains provider and overrides; approval form fields cannot replace them. The worker reconstructs that payload and calls the existing digest-rechecking `next()`. Tickets are consumed once; a replacement run preview invalidates the previous ticket even when the new selection fails. Configuration revision changes invalidate the request. Repository changes are rejected through the controller, with native drift entering explicit recovery. Tests independently exercised forged approval fields, replay, stale settings, replacement previews and native repository/executable changes.

Codex readiness reports disabled execution and outstanding compatibility/acceptance. Compatible fake-package inspection still produces no executable UI ticket. CLI execution refuses Codex before executable approval. `CodexBackend.run()` unconditionally raises and records no process start; no enabling setting was found.

## 5. Monitoring and cancellation

`Harness.progress()` reads stored state and projected transport evidence without the execution guard or interruption-mutating `state()`. Progress routes likewise avoid that mutation. Tests verified unchanged state bytes and progress/cancellation availability while the guard was held, including an actual trusted fake supervisor.

Active run identity determines the request and execution records. Requested model/effort are separate from transport-reported values; missing usage/metadata remain null or visibly unknown. Start/finish times and elapsed duration are available. Supervisor events retain bounded, allowlisted types/times and limited usage fields; command, message, reasoning and raw error payloads are discarded. The UI shows only the latest ten projected events during polling.

Cancellation forms and CLI require the intended run ID. Changed identity is rejected; supervisor-not-ready errors explicitly invite retry. Signalling verifies supervisor process identity. Responses describe a cancellation request, not confirmed termination; actual terminal outcome and cleanup determine recovery. Simulation does not advertise supervisor cancellation.

JavaScript inspection found sequential polling, caught fetch/JSON errors with retry, and reload/return on terminal state, without automatic next-stage execution. An interrupted persisted `running` record requires the existing guarded “Check interrupted run” action; polling itself correctly does not recover it. The live metadata omission is B3-IR-002. No other syntax or lifecycle defect was confirmed by source inspection. JavaScript runtime/syntax-tool and real-browser verification remain outstanding.

## 6. Execution history and recovery

`invocation_history()` associates stored requests and evidence with each summary's run ID. Requested selection and provenance remain distinct from reported actual execution configuration. Unknown usage is not fabricated as zero. Per-run and cumulative changes, hashes, available diffs, engineering results, outcomes and failure evidence are accessible. Engineering reports remain the default primary documents; execution/configuration detail is expandable.

Evidence navigation accepts only generated document IDs from a fixed stored-artifact allowlist, using `safe_path()` for reads. It does not expose arbitrary repository files, transport jobs, scratch, raw stdout or authentication files. JSON/diff evidence is escaped as preformatted text; report Markdown retains disabled raw HTML, links and images. No confirmed sensitive-data exposure was found. These controls do not establish that arbitrary owner-supplied report text contains no sensitive information.

Report revision comparison remains within a logical document. Closure selection retains the authoritative closure artifact and recorded ordering; findings, feedback and historical decisions are preserved. Maintained document/lifecycle regressions passed. The earlier FR-001 test now scopes image/link checks to document content and separately checks the approved header logo; its actual HTTP execution remains outstanding here.

Recovery tests cover unchanged deterministic no-start failure, failed execution, interruption/cancellation and between-stage drift. No-start failure allows explicit resume and fresh approval. Reconciliation-required states block resume/replan and hide those UI actions. Known cleanup and ordinary drift offer adoption preview without a stop statement.

Unknown termination first requires a reasoned owner `STOPPED` statement bound to run and execution digest, without source observation. Only then may reconciliation preview inspect source; adoption requires a separate current digest, reason and explicit approval. Live supervisors and changed execution evidence invalidate the relevant operation; changed source invalidates adoption. Reconciliation records provenance and restarts planning, without repairing source, resolving findings, granting acceptance or launching execution. Fresh planning, independent plan review and invocation approval remain required. B3-IR-001 identifies the separate CLI status exception to this ordering.

## 7. CLI parity

[`cli.py`](../../src/engineering_harness/cli.py) exposes settings show/set, independent `inherit` values, provider selection (`--backend`/`--provider`), invocation overrides, readiness, preview, progress/watch, exact-run cancel, history, reconciliation and confirm-stopped across activity/docs/ops commands. Existing simulated forms remain compatible. Progress/watch terminates when execution ceases to be running; Ctrl+C ends monitoring without claiming cancellation.

Execution requires interactive `APPROVE`; recovery separately requires `STOPPED` and adoption `APPROVE`, with a reason and inspected digest. Errors identify stale configuration, unsupported choices, disabled provider, supervision readiness and recovery requirements. No parallel workflow or approval implementation was found. The status inspection defect must be corrected to meet recovery parity.

## 8. UI usability, security and proportionality

The maintained branding, dashboard/project navigation, horizontal progression, persistent action bar, central reports, revision navigation, Findings/Feedback tabs and collapsed history remain present. Closed/abandoned states retain their distinct presentation and action restrictions. New settings and optional invocation controls are compact; readiness, technical approval and execution evidence remain expandable. Successful stages require only the established next-stage approval. No unnecessary owner stop/adoption step was added to successful execution or known drift.

The existing Host/Origin/session/CSRF middleware covers the new routes in source. Settings, preview, approval and recovery mutations retain guarding. Progress is read-only; cancellation deliberately bypasses the execution-held guard while retaining exact-run validation and POST boundary controls. Form parsing remains bounded; the settings form fits the retained field limit. CSP, escaping, safe Markdown, fixed evidence selection and loopback service binding remain present.

**Direct route-function tests do not verify HTTP middleware.** Passing worker/template/endpoint tests establish integration behaviour only; they do not prove actual Host/Origin/session/CSRF handling through HTTP. The maintained HTTP module and browser checks remain acceptance work. No dependency or host security change is warranted to obtain results in this runner.

The implementation reuses JSON/Markdown storage, existing locks/tickets, one worker and minimal local JavaScript. No frontend framework, extra monitoring infrastructure or native enablement was introduced. No demonstrated need for cosmetic redesign or additional owner controls was found. Duplicate access to technical artifacts through the viewer and collapsed invocation detail does not establish a usability defect. The two findings call for narrow corrections and focused regression coverage.

## 9. Actual independent verification

From `engineering-harness`, using the prepared environment and maintained pytest infrastructure:

```bash
python -B -m pytest -q --ignore=tests/test_ui.py \
  -k 'not offline_boundary_probe' -p no:cacheprovider \
  --basetemp=/tmp/n3-b3-independent-tests --tb=short
```

**Actual result: 98 passed, 1 deselected in 65.63 seconds.** This includes B3 configuration/ticket/worker, direct UI route/template, CLI, fake supervision/cancellation, recovery and evidence cases, plus relevant B2 and simulated workflow regressions. The offline boundary probe was deliberately deselected. The known-stalling HTTP module was excluded and not retried. This is not a full-suite or native isolation pass.

Additional independent verification:

- Reused the maintained fixture constructors and trusted fake backend in a temporary `/tmp` workspace, forced a failed invocation's cleanup evidence to unknown, and instrumented `Harness.repo_state`. CLI `activity status` returned 0 and performed **one actual source observation before any stop statement**, while `recovery_readiness().stop_required` remained true. This establishes B3-IR-001. No maintained test was edited or added.
- Parsed all **21 Python source/test files** with `ast.parse` and compiled all **9 Jinja templates** in memory with the application's filters. An initial standalone template probe omitted those filters and failed at setup; the corrected probe passed. This was not an application defect.
- Inspected modified JavaScript for syntax, timer lifecycle, response handling, terminal transition and projection fields. Current Node resolves to `/snap/bin/node`; the implementation report records its confinement startup failure. No usable JavaScript syntax/runtime result was obtained or claimed, and host settings were not changed. B3-IR-002 is established by the explicit source projection, without a browser-execution claim.

The implementation report's final **98 passed / 1 deselected in 68.03 seconds**, compileall results and blocked HTTP/Node attempts remain implementation-stage evidence. Earlier owner local/full-suite results and successful B1 probes remain owner-provided historical evidence with their original scope; they were not relabelled as independent B3 results. No owner-provided full HTTP/browser result tied to this final B3 source was established by this review.

## 10. Confirmed findings

### B3-IR-001 — CLI status observes source before required stop confirmation

**Severity: High · Category: in-scope recovery integration defect · Acceptance-blocking.**

**Affected path/evidence:** [`cli.py`, `status()`, lines 84–89](../../src/engineering_harness/cli.py), and `main()`'s status dispatch. After obtaining shared state and printing stored progress, status unconditionally invokes `harness.repo_state(...)` whenever an expected snapshot exists. It does not check unknown execution cleanup or the bound owner stop statement. `state()` correctly blocks/reconciles interruption conservatively, but an already blocked unknown-cleanup state still reaches this separate inspection.

**Independent reproduction:** use the maintained `native` fixture with a trusted fake failure, mark its stored cleanup unknown as in the maintained recovery tests, confirm `stop_required == True`, then invoke `main([...,'activity','status',project,activity])` while wrapping the real `Harness.repo_state`. Result: exit 0, one repository observation, and stop confirmation still required afterward. Maintained explicit-recovery tests do not exercise this status path.

**Impact:** a normal information command bypasses B3-005's accepted ordering and observes potentially changing source before termination is established. It does not adopt the tree or grant execution, but that does not satisfy the inspection prohibition. No live Codex incident occurred; the public provider remains disabled.

**Smallest proposed correction, not implemented:** make status use stored evidence while source inspection is unavailable, deriving availability from shared recovery rules. Preserve normal source status for safe states. Add a focused regression proving zero source observations for unknown termination before confirmation, while retaining known-cleanup/drift behaviour. Do not add an extra owner action for ordinary status or successful execution.

### B3-IR-002 — Live polling drops reported execution configuration

**Severity: Medium · Category: in-scope monitoring presentation defect · Focused correction required.**

**Affected path/evidence:** [`factory.js`, lines 59–60](../../src/engineering_harness/ui/static/factory.js); [`activity.html`, execution monitoring](../../src/engineering_harness/ui/templates/activity.html). The initial server render includes `progress.execution`, but every successful running poll replaces that content with only state, elapsed seconds, usage and events. `info.execution.reported_model` and `reported_reasoning` are never rendered by the poller. Static surrounding text shows requested settings only.

**Impact:** when actual metadata is available or arrives after page load, it disappears or never appears during live monitoring. The owner cannot compare requested and reported configuration there. Controller JSON, CLI progress and terminal/history evidence retain the values; no configuration substitution or approval corruption was found.

**Smallest proposed correction, not implemented:** include clearly labelled reported model/effort in the existing polling projection, retaining explicit unknown values and separate requested labels. Verify the projection when metadata becomes available and at terminal transition. No framework or new endpoint is needed. This is source-confirmed; runtime/browser behaviour beyond that explicit assignment remains unverified.

## 11. Outstanding native and manual acceptance

These are verification requirements, not additional confirmed defects:

1. Run the maintained complete suite, including `tests/test_ui.py`, in the normal prepared terminal against the corrected final source. Retain actual HTTP Host/Origin/session/CSRF, guarded mutation and safe-rendering results separately from direct route tests.
2. Verify JavaScript syntax/runtime and browser polling, terminal refresh, error/retry and cancellation feedback. Check desktop/narrow layout, keyboard/focus, branding/navigation, sticky actions, all three simulated workflows, revisions/findings/feedback and closed/abandoned states in fresh disposable records.
3. Retain native acceptance for effective configuration and managed/account/project inheritance, actual enabled tool inventory and disabled delegation/optional capabilities, provider authentication versus agent-tool/network access, and remaining relevant native boundary routes. Do not repeat successful B1 command probes or obsolete exact-file investigations.
4. Retain authenticated model availability and CLI version compatibility acceptance. Source admits reviewed **0.177.1** only; installed **0.177.4** remains unaccepted. Bundled catalog support does not establish account availability.
5. After separate native boundary acceptance and explicit owner authority, retain separately approved authenticated read-only acceptance, bounded direct-write acceptance and the genuine UI engineering workflow, with fresh approval for every invocation and separate owner closure/commit authority.

No native acceptance was undertaken in this review. B3 acceptance must not enable execution or imply any of those gates have passed.

## 12. Recommendation

Correct B3-IR-001 and B3-IR-002 through the existing controller/presentation mechanisms, then independently verify those corrections and the relevant regressions. Retain full HTTP/browser acceptance as outstanding until actual results exist. The remaining reviewed integration is proportionate and provides a suitable basis for B3 acceptance after those focused corrections; no general architecture or UI redesign is warranted.

Real Codex execution must remain unconditionally disabled pending the separate native and authenticated acceptance requirements. Review stops with this report; no corrections were implemented.
