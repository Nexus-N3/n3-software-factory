# B2 independent implementation review

15 December 2026 · Independent review · Live execution remains disabled

## 1. Executive assessment

**B2 is a credible implementation foundation, but requires focused corrections before its recovery and configuration contracts should be integrated as accepted B3 behaviour.** Five confirmed findings concern premature recovery inspection, an inaccessible drift-recovery route, loss of cumulative attribution after an initial failure, admission of a delegation-associated reasoning setting, and excessive prompt duplication. These require corrections, not architectural redesign.

The implementation follows CDX-ADR-001: native execution observes the persistent registered working tree directly. It does not import model patches, create candidate source workspaces or automatically roll back source. Existing specialist, finding, plan-review, acceptance and owner-closure controls remain in the shared controller. Public `CodexBackend.run()` unconditionally refuses execution; there is no configuration switch enabling it.

Independent supported regression verification returned **78 passed, 1 skipped in 55.01 seconds**. Passing tests do not resolve the five findings or establish authenticated execution safety. B1's successful owner command probes remain valid evidence with their original scope. Effective native exec configuration, complete tool restrictions and authentication separation remain acceptance blockers, rather than demonstrated implementation failures.

## 2. Requirements compliance

Authority reviewed: [AGENTS.md](../../AGENTS.md), [requirements v0.6](../requirements-v0.6.md), the applicable initial implementation plan, all six policies, nine specialist definitions, fixed process contracts and three workflows; [restricted integration plan v0.2](../2026-12-15-restricted-codex-integration-implementation-plan-v0.2.md), [CDX-ADR-001](../2026-12-15-restricted-codex-integration-owner-decision.md), revised B1 assessment/verification and the [B2 implementation report](2026-12-15-restricted-codex-b2-implementation-report.md). The ADR and v0.2 supersede historical candidate/exact-file provisions. Those decisions are not reopened here.

| Requirement group | Assessment |
| --- | --- |
| CDX-001, 007: provider and validated evidence | Substantially implemented and fake-process tested. Native schema/event compatibility remains acceptance work. Prompt duplication requires correction (B2-IR-005). |
| CDX-002, 005, 006, 008: auth, isolation, fresh context | Intended configuration is explicit; fresh non-resumed ephemeral exec and explicit specialist context are implemented. Native effective authority is unaccepted; reasoning catalog issue B2-IR-004 applies. |
| CDX-003, 014: exact root eligibility | Canonical factory-test, registration, fixture flag and marker checks are present. No broader execution root is admitted. |
| CDX-004, 012; CTL-08: working-tree authority and evidence | Direct source/Git observation and scope checks are implemented. Earlier successful-stage changes are accepted as expected state. Recovery and cumulative-attribution defects remain (B2-IR-001–003). |
| CDX-009, 010, 017: interfaces, monitoring, invocation choices | Shared backend/settings/progress/cancel interfaces exist. Complete CLI/UI integration is correctly deferred to B3. |
| CDX-011; CTL-06: failure and explicit recovery | Partial files are preserved, failures block and no retry occurs. Recovery is not yet correct in all reviewed cases. |
| CDX-015, 016, 018–020: defaults, validation, approval, provenance | Fieldwise precedence and approval binding are implemented. Account availability remains unknown. Bundled support alone is insufficient to admit `ultra`. |
| CDX-013: genuine engineering workflow | Not demonstrated and not authorised in this review. Gates 3–5 remain later acceptance work. |
| Existing engineering/review/closure controls | Preserved in inspected contracts and supported regression tests. Full HTTP regression verification remains outstanding. |

## 3. Provider and configuration review

`configuration.argv()` constructs a list, with approval policy before `exec`, literal TOML overrides, explicit cwd/model, ephemeral execution, schema/final-response paths and stdin prompt. `execution._worker()` uses `Popen` with the default `shell=False`, explicit environment, closed inherited descriptors and a new session. No resume, fallback provider, arbitrary CLI argument injection or result-driven command execution was found.

Independent help-only inspection of the retained **0.177.1** executable confirmed the advertised options used by the adapter. Both root and exec help exited zero using a fresh empty HOME/CODEX_HOME under `/tmp`. This proves option availability, not override semantics or successful exec loading. TOML construction also passed maintained round-trip tests. The historical `candidate_argv()` helper is not the native execution path; its older sandbox flags do not describe the implemented profile.

Each prompt includes approved requirements, process texts, explicit specialist instructions, prior reports, context, findings and scope. Final responses must have exactly the required schema fields, valid output names, strict types, safe paths and valid stage outcomes. Duplicate JSON keys, non-finite constants, malformed findings, invalid resolution references and model-declared native source patches are rejected. Zero exit and a final response alone are insufficient: a completed turn and controller checks are required.

The supervisor bounds combined stdout/stderr consumption, final-file polling and elapsed execution; adapter final reads are bounded separately. Progress retains at most 200 projected events, integer token usage, timings and limited reported model/effort metadata. Commands, message/analysis text and raw stderr are discarded. Requested and reported configuration remain separate, absent metadata stays null and reported mismatches block. The internal transport remains testable without weakening the unconditional public guard.

Native profiles derive access from fixed contracts: write for implementation/correction, read for repository specialists and no repository grant/action shell for operational guidance. `.git` and recognised top-level environments are read-only; sensitive subtree denials, runtime denials and scratch grants follow B1's successful shape. Dependency reads require explicit configuration and are checked against private factory roots, registered repositories and sensitive locations. Environment identity checks avoid package-content hashing and require reviewed reads for external interpreter targets. They attest selected identity/configuration, not complete installed-package integrity.

Provider HOME/CODEX_HOME retain native authentication; tool HOME/TMPDIR point to scratch, inheritance is disabled and agent sockets/API credentials are absent from the constructed environments. No authentication files were read in this review. These are sound implementation intentions, not proof that all native tools enforce the separation.

Empty MCP/hook tables, feature flags, app defaults and user-config/rule suppression cannot yet be assumed to erase every managed, account or project layer. `effective_tool_inventory` explicitly remains null. There is no confirmed inheritance bypass from this review; actual effective loading and tool inventory are Gate 2 blockers. The smallest useful next verification is a credential-free inspection of the **generated exec configuration**, with synthetic inherited entries and an effective tool inventory, followed only by denial checks on newly relevant routes. Repeating the successful B1 command probes would not answer that question.

The workstation's current `codex` symlink now resolves to **0.177.4**; the retained 0.177.1 package remains available. The implementation correctly rejects an unreviewed version. This is an environment/acceptance observation, not a request to loosen the pin or evidence of backward compatibility failure.

## 4. Repository and workflow integrity review

Eligibility is enforced through `codex_repository()`, independently of model selection. Ordinary-checkout validation rejects redirected/shared Git storage, unsafe config and unsupported source layouts. Entry evidence includes root identity, HEAD, branch, index, tracked/untracked hashes, ignored files outside recognised environments and full Git metadata hashes. Native post-run changes come from filesystem comparison. Additions, modifications and deletions are represented explicitly; unambiguous exact-content renames receive hints. Edited renames remain deletion/addition evidence, which is sufficient and honestly limited.

Write requests refuse protected pre-existing owner edits. Approved changes from preceding successful stages update expected snapshots, so an implementation's dirty tree does not itself block independent review. Read-only deltas, out-of-scope paths and Git/identity changes block progression. Unsafe post-run layouts produce unknown state rather than a false unchanged claim. Failed-process and malformed-response tests establish that partial changes survive and are observed when cleanup is known.

The native branch never calls synthetic patch application. `candidate.json`/application journals remain simulation mechanisms, and separate documentation transfer retains its own controls. No automatic rollback, reset, repair, stash, branch manipulation or patch promotion was introduced. Source restrictions intentionally combine native repository authority with engineering instructions and after-state review. No universal detection of transient edits or authorship attribution is claimed.

B2-IR-002 prevents a complete recovery path after between-stage metadata drift. B2-IR-003 makes cumulative evidence incomplete after an initial failed run, although the actual file and the failed run's individual evidence remain preserved. The actual tree remains authoritative in both cases; the controller evidence needs correction.

## 5. Approval integrity

Requests bind process/role texts, requirements, context, prior reports, findings, scope, repository state, executable/package identity, selected model/effort, provenance, settings/catalog/configuration revisions, environment/dependency grants, schema and execution bounds. `_next()` reconstructs the request after confirmation and rejects digest changes. Settings saves use expected revisions; invocation overrides do not persist defaults. Existing single-use UI approval tickets and shared locking remain presentation/controller controls.

`reconcile()` records a reason and a bound observed state, invalidates plan review/binding and returns to planning. It does not mark findings resolved, grant acceptance or close an activity. Required independent review and fresh invocation approvals remain intact. The defects below concern when reconciliation inspects, whether it can be entered, and which baseline it preserves; no successful bypass of mandatory review was established.

B3 callers must continue holding the controller guard for settings/reconciliation mutations. Progress and cancellation intentionally avoid that lock. The new methods do not constitute permission to expose unbound state-changing HTTP routes.

## 6. Supervision and recovery assessment

The Linux supervisor is a cohesive bounded subprocess helper, proportionate to the detached-descendant and controller-death requirements. A short-lived worker establishes subreaping and parent-death signalling, drains nonblocking streams and kills/reaps descendants. pidfd signalling and start-time checks avoid blindly killing recycled PIDs. Maintained tests independently passed for cancellation, timeout, detached descendants and coordinator death. Host loss, supervisor SIGKILL and unkillable processes are not claimed solved.

Transport, controller and engineering outcomes are recorded separately. Authentication/configuration failures, provider failure, unexpected exits, incomplete/invalid events, output overflow, timeouts, cancellation and invalid final responses have exercised classifications. Unknown cleanup blocks normal `_observe_native()` source inspection. However, the subsequent reconciliation preview defeats that ordering (B2-IR-001).

Ordinary successful fake invocations progress to the next owner approval without an additional reconciliation ceremony. Explicit recovery/replanning after a failed or uncertain run is justified by the plan. No additional recovery framework is needed; the defects call for small controller corrections and focused maintained regression cases.

## 7. Model and reasoning configuration assessment

Factory default `gpt-6.1-sol` / `medium`, optional fieldwise specialist defaults and per-invocation overrides resolve in the required order. Completed choices are checked against per-model effort support. Non-null legacy project choices are refused pending explicit reconciliation. Model selection does not alter fixed specialist authority. Bundled availability and authenticated account availability are correctly distinguished in provenance.

Independent static extraction of the retained 0.177.1 binary's bundled model object found:

| Effort/field | Bundled meaning | Initial factory assessment |
| --- | --- | --- |
| low, medium, high, xhigh | Increasing reasoning depth | No demonstrated conflict with the sequential specialist model. Account acceptance remains required. |
| max | “Maximum reasoning depth for the hardest problems” | No evidence that this effort itself delegates. It can remain an explicit choice, with medium as the default; cost/availability are unverified. |
| ultra | “Maximum reasoning with automatic task delegation” | Inappropriate to admit merely because bundled; B2-IR-004. |
| `multi_agent_reasoning_effort: xhigh` | Separate multi-agent metadata | Does not establish that ordinary xhigh invokes delegation. No finding against xhigh on that basis. |

The inspected binary SHA-256 was `601d7a778446c76f8d1df3521d5a72b4a302fd758785f07d533e6ae185230b40`. Extraction read package bytes, not authentication or account model caches. No authenticated model query occurred.

## 8. Performance and proportionality assessment

The architecture remains small: Python modules, existing locks and JSON/Markdown evidence, without a cache, database, index service or alternate orchestration engine. Full source and metadata hashes support exact drift detection and are reasonable for the bounded initial fixture. Installed package contents are not individually hashed by `resource_identity()`.

There is nevertheless substantial repeated work. Each native `_request()` performs a normal source snapshot and then `direct_snapshot()` performs another. `_next()` calls `_request()` before and after confirmation; a separate preview adds another pass. Normal completion performs the direct after-snapshot and two more ordinary snapshots. Executable hashing and JSON serialisation also repeat. Full Git objects/history are hashed for direct observations, so the 200 MB metadata and file-count limits will exclude some ordinary established repositories. This limitation should be visible; broader repository support is not part of this review's corrective scope.

Two operations are less bounded than their descriptions imply. `git_read()` uses `capture_output=True` and checks stdout length only after completion, with no corresponding stderr-size check. Its 15-second timeout is a time bound, not a memory bound. Also, ignored-file discovery enumerates `.venv`/`node_modules` contents through Git before Python skips them. Thus the implementation avoids hashing their contents but can still traverse their entire file trees. Generated outputs outside those three recognised directories are hashed as source and must fit the scope/size restrictions or redirect to scratch. There is no general approved-output classification interface.

These are concrete implementation observations, not measured large-repository performance results. Optional follow-up is to bound controller Git reads during collection and exclude recognised environment trees before ignored enumeration, using existing mechanisms. No optimisation framework is justified. Required correction B2-IR-005 is different: repeated full snapshot data already causes a reproducible failure on a small-content, moderate-file-count fixture.

Evidence stores request snapshots/baselines, after-state, state-level snapshots, cumulative path records and cumulative diffs repeatedly. This is tolerable for the initial small fixture but contributes avoidable prompt and storage volume. Preserve authoritative private approval evidence; send the model only the context it needs. Keep security rechecks at approval/use boundaries rather than introducing a persistent cache to save them.

## 9. Actual verification performed

**Independent execution in this review:**

- `python -m pytest -q --ignore=tests/test_ui.py -p no:cacheprovider` from the harness root: **78 passed, 1 skipped in 55.01s**. The skip was the existing Bubblewrap test's `NETLINK_ROUTE socket: Operation not permitted` startup failure. It is not a native enforcement pass. The successful B1 native diagnostic was not rerun.
- Help-only calls to the retained 0.177.1 executable's root/exec help with a fresh empty `/tmp` HOME/CODEX_HOME: both exited zero; all native adapter option names were advertised. No exec session, model request or authentication occurred.
- Static extraction of that package's bundled model descriptions and binary hash, plus inspection of the current executable symlink. No account availability was inferred.
- Focused probes reused maintained `setup`/`native` fixtures through a temporary script, `/tmp/n3_b2_independent_probes.py`. All repositories/workspaces were newly created under `/tmp`; only trusted Python fake processes ran. The script reproduced metadata-drift deadlock, snapshot-before-confirmation, prompt overflow and initial-failure cumulative omission. It did not weaken or modify maintained tests. Essential reproduction steps/results are retained in section 10 so the report does not depend on temporary files surviving.
- Read-only inspection of `/tmp/n3-codex-b1-bs9amnmi/results.json` confirmed status `repository-command-probes-passed` and SHA-256 `23088aa228f7ad9ae0e9a6308c50cb7384c3c1a5ceb2ac86bae8265ddfbfd644`, matching the documented owner evidence.

**Implementation-stage evidence:** the B2 report records its own intermediate/final focused and supported suite results, including the HTTP TestClient startup stall. Those are historical implementation results, not this review's runs. This review did not retry the known-stalling HTTP tests.

**Owner-provided local evidence:** revised B1 records 31/31 read-only-before, 44/44 write and 36/36 read-only-after checks, unchanged Git/environment/private sentinels and successful source persistence/local tests. Inspecting its retained result does not make this an independently executed native trial.

**Outstanding:** full HTTP regression results, effective native exec acceptance, authenticated account/model availability and Gates 3–5. No dependencies/security settings changed; no registered target, existing activity record, application source, policy or maintained test was modified. No authenticated agent, provider enablement, commit, push, merge or deployment occurred. Disposable Git commits were fixture setup only. The maintained deliverable is this report.

## 10. Confirmed findings requiring correction

Severity reflects the future execution contract; the unconditional live guard prevents present authenticated exposure. High means a required execution-safety invariant fails; medium means a demonstrated correctness/configuration/operability defect. Each finding is in scope and requires owner disposition before acceptance.

### B2-IR-001 — High — Reconciliation inspects source before unknown termination is confirmed

**Category:** blocker; CDX-011, v0.2 §7. **Affected path:** `src/engineering_harness/workflow.py:484–506`, particularly `direct_snapshot()` at line 494.

`_observe_native()` correctly declines terminal inspection when `cleanup_complete` is false. `reconciliation_preview()` subsequently rejects only a surviving supervisor identity and then snapshots the tree unconditionally. Only afterward does `reconcile()` require `processes_verified_stopped=True`. A dead supervisor does not establish that detached descendants stopped.

**Independent reproduction:** fail a trusted fake invocation, set its disposable execution record's cleanup status to false, wrap `workflow.direct_snapshot` to count observations, and call `reconciliation_preview()`. It performed **one source snapshot before owner confirmation**, while returning `owner_process_confirmation_required=True`. The existing maintained unknown-cleanup test exercises this ordering without detecting the problem.

**Impact:** a recovery snapshot/digest can be collected while unknown descendants still write, violating the required stop-before-inspection invariant. No live descendant was used for this probe; the confirmed defect is the unconditional ordering.

**Proposed disposition:** gate source observation on reliable cleanup evidence or a separately recorded explicit owner stop confirmation, then generate/revalidate the observed-state approval. Keep the existing locks and recovery operation; no process framework redesign is needed.

### B2-IR-002 — Medium — Between-stage metadata drift has no usable owner recovery route

**Category:** blocker; CDX-011/012, v0.2 §4. **Affected path:** `src/engineering_harness/workflow.py:280–282`, `484–487`, `637–669`.

After one successful fake planning run, create `.git/owner-note` in the disposable repository. Preview rejects the changed metadata and asks for owner reconciliation. `reconciliation_preview()` then says **“No repository reconciliation pending”** because the rejection did not set that state. Explicit `replan()` succeeds, but leaves `expected_native_snapshot` unchanged: the next preview rejects the same drift again.

**Impact:** the safety check blocks correctly, but the advertised recovery is inaccessible. An owner must remove the change externally or manipulate records/start another activity; supported explicit adoption cannot proceed. Replanning must not silently adopt Git changes, either.

**Proposed disposition:** provide a bound owner reconciliation path for detected prelaunch drift, invalidate affected approvals and retain provenance before adopting the new expectation. Verify recovery through a newly approved plan/review rather than merely testing the initial rejection.

### B2-IR-003 — Medium — Initial failed-run additions disappear from later cumulative change evidence

**Category:** blocker; CDX-007/012, CTL-08, ENG-06. **Affected path:** `src/engineering_harness/workflow.py:283`, `389–391`, `498–520`.

`native_baseline` is persisted only after successful completion. Until then, baseline construction merges current observed files with the original ordinary baseline. A file added by the first failed native invocation therefore enters the next baseline as though it already existed before the activity.

**Independent reproduction:** the first fake planner writes `partial.py` and exits 1. Reconcile with explicit adoption, restore the fake's successful response and run planning again. The original activity baseline does **not** contain `partial.py`; the reconstructed native baseline **does**, and the later `changes.json` reports `cumulative: []`.

**Impact:** the file and failed-run delta survive, but the advertised cumulative view hides an adopted activity addition. Git diff against HEAD also omits that untracked file, making accurate cumulative attribution necessary.

**Proposed disposition:** retain the immutable native entry baseline before the first attempted invocation and carry it through failure/reconciliation, with explicit provenance for any approved baseline revision. Verify cumulative additions after a first-run failure; do not introduce source copies or replay.

### B2-IR-004 — Medium — Catalog admits a reasoning setting explicitly associated with automatic delegation

**Category:** blocker for initial configuration acceptance; CDX-008/020, v0.2 §6. **Affected path:** `src/engineering_harness/configuration.py:13`, `19–29`, `60–72`; configuration restriction at `177–178`; `tests/test_execution.py:110` asserts the full catalog.

The allowlist admits `ultra` for every specialist/default/override. The reviewed 0.177.1 bundled description explicitly associates that level with automatic task delegation. `features.multi_agent=False` is an intended restriction whose effective interaction with this setting has not been established. The B2 report acknowledges the metadata but still treats all listed levels as admitted choices.

**Impact:** initial settings offer a capability-associated choice inconsistent with the approved separately invoked specialist model. This review does **not** claim a delegated agent was launched or that the feature flag is bypassed.

**Proposed disposition:** exclude `ultra` from the initial factory allowlist pending separately approved capability evidence/decision. Retain `medium` as default. There is no equivalent evidence requiring exclusion of `max`; bundled support still establishes neither account availability nor cost acceptance. Update the catalog assertion through an authorised correction, not during this review.

### B2-IR-005 — Medium — Repeated snapshot payloads exceed prompt limits well below repository limits

**Category:** blocker for the claimed bounded repository interface; CDX-001/007, OBJ-05. **Affected path:** `src/engineering_harness/workflow.py:267–288`; `src/engineering_harness/backends.py:75–77`, `129–135`.

The prompt serialises the entire private request, including ordinary snapshot, full native before-state and full activity baseline. Per-file/index information and Git metadata are repeated even though the model can inspect the repository directly.

**Independent reproduction:** add/commit 2,200 tiny Python files in a disposable fixture, then create a fresh clean activity. It has **2,203 observed files and 27,579 source bytes**, below the stated 20,000-file/200 MB limits. Preview succeeds, but the resulting prompt is **2,200,774 bytes**, exceeding its 2,000,000-byte limit. Approving the fake invocation fails with **“Approved prompt exceeds execution limit”** before a provider subprocess starts and nevertheless enters failure/reconciliation handling.

**Impact:** moderate repositories fail because of internal evidence duplication; a deterministically knowable prelaunch failure also imposes unnecessary recovery work. Raising the prompt limit alone preserves the duplication and cost problem.

**Proposed disposition:** keep full bound evidence in private controller records, project only useful bounded context/digests into the model prompt, and validate transport size before presenting an executable approval. Reuse the current request/transport architecture; no cache/database is required.

## 11. Remaining integration acceptance checks

These are **acceptance blockers requiring later verification**, separate from confirmed code defects:

| Check | Smallest meaningful next evidence |
| --- | --- |
| Effective exec config and inheritance | Credential-free validation of the generated 0.177.1 exec overrides, synthetic inherited MCP/hooks/apps/project entries and effective tool inventory. Establish strict parsing/merge semantics and preservation of engineering instructions. |
| Native tools and delegation restrictions | Inventory enabled shell, patch/file, code-mode, image, hosted/network and delegation routes. Exercise only unverified enabled routes against synthetic denied resources; keep unnecessary routes disabled. Do not repeat B1's passed command matrix. |
| Auth/tool boundary and provider networking | Separately authorised native acceptance establishing tool denial of synthetic auth/private resources, relevant `/proc`/fd/socket/alias/hardlink routes and tool networking while provider authentication remains available. Do not inspect real secret contents. |
| Native CLI/result integration | After boundary acceptance and explicit owner approval, one fresh read-only factory-test invocation validating structured output/events, requested/reported metadata, usage and unchanged tree/Git. Account availability must be observed; no fallback. |
| Direct writes and workflow | Only after read-only acceptance, approve the small write trial and then the genuine UI workflow, with actual cumulative files/tests, unchanged Git metadata and owner closure (Gates 4–5). |
| HTTP regressions | Owner/local normal-runner `python -m pytest -q`, preserving security/dependencies. This review deliberately excluded known-stalling `tests/test_ui.py`. |
| Runtime version | Explicitly establish the reviewed executable/version used for later acceptance. The current symlink upgrade does not transfer 0.177.1 acceptance to 0.177.4. |

**Optional improvements:** reduce redundant source scans/JSON evidence where measurements justify it, bound controller Git output during collection, and exclude recognised environment trees before ignored enumeration. These do not justify a new persistence/optimisation layer or broadened checkout support.

**Observations requiring no action:** retain direct-tree authority, conservative unsupported-layout rejection, exact-content rename hints, null unavailable actual-model metadata, the executable version pin and explicit recovery after uncertain execution. Repository-wide write authority cannot prove absence of transient source rewrites; the accepted instructions/observation/review boundary remains appropriate. Ordinary successful invocations need only the existing next-stage approval.

## 12. Recommendation for B3 progression

**Request focused B2 corrections and independent verification of B2-IR-001–005 before accepting the new recovery/configuration contracts as B3's foundation.** The current architecture can be retained. No redesign, candidate workspace, exact-file enforcement, automatic source repair or new service is warranted.

B3 interface preparation may proceed with simulation and the unconditional live guard, but should not encode the defective recovery sequence or expose `ultra` as an accepted initial choice. Completion of B3 interfaces does not waive Gate 2 or authorise authenticated execution. Resolve the findings through the existing owner-selected correction/review process, obtain the outstanding HTTP/native evidence, and retain separate owner approval for every later real invocation.
