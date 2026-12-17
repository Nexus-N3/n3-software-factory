# Restricted Codex integration — implementation plan v0.2

| Field | Value |
| --- | --- |
| Date | 15 December 2026 |
| Status | Proposed for owner approval; design revision only |
| Architectural authority | [Owner decision CDX-ADR-001](2026-12-15-restricted-codex-integration-owner-decision.md) |
| Predecessor | [Original restricted integration plan](2026-12-15-restricted-codex-integration-implementation-plan.md), retained unchanged |
| Evidence update | [B1 evidence and revised verification](2026-12-15-restricted-codex-b1-design-revision.md) |
| Coverage | CDX-001–020, with amended execution/workspace requirements identified in §11 |

## 1. Intended result and design change

The factory coordinates human-approved engineering against a **persistent registered local working tree**. Planning, implementation, independent review and corrections all use the same repository, branch, environment and current files. A completed activity presents an accepted working tree ready for a separate owner-authorised commit.

Implementers and correctors receive repository-directory write authority. Their approved engineering scope remains binding through the reviewed plan, selected findings, explicit instructions, observed changes and owner decisions. Read-only specialists retain read-only maintained source and access to scratch/local verification tools. Models do not determine authority.

This replaces the original integration plan's per-invocation source copies, exact-file source mounts, candidate extraction and trusted change-promotion pipeline. No source synchronisation, virtual development environment, Git replacement or automatic rollback is required. The architectural decision is already made; approval of this concrete implementation plan and later real execution are separate gates.

The initial real execution root remains exclusively `/home/mike/Desktop/apps/dev/factory-test`, with its existing disposable-fixture registration and valid marker. Nexus N3 Core and every other registered project remain simulated. Preserve Python, FastAPI, Jinja2, minimal JavaScript, JSON/Markdown storage, shared CLI/UI controller, specialist roles, finding decisions, review gates and owner closure.

This assessment changes documentation only. No provider, diagnostic, agent/policy definitions, UI or registered repository was modified or executed. No authenticated invocation, dependency installation or Git mutation occurred. The real provider remains disabled.

## 2. Current foundation and proportionality

The original assessment and [requirements v0.6](requirements-v0.6.md), [initial plan v0.3](implementation-plan.md), architecture, onboarding and historical reviews remain the baseline. Current source inspection confirms the same reusable mechanisms:

| Mechanism | Retain or revise |
| --- | --- |
| `CodexBackend` prompt/schema/event helpers and one provider contract | Complete this adapter. No parallel orchestration mechanism. |
| `process.CONTRACTS`, strict workflow definitions, role/policy/template digests | Retain workflow structure and gates. Update implementation/correction authority descriptions through reviewed changes. |
| `_request()`, single-use UI tickets, approval digest/recheck and `approval_version` | Extend effective execution/configuration binding; retain stale/replay protection. |
| Repository validation, safe Git reader, hashes, dirty-state tracking and repository/workspace locks | Reuse for entry/exit and cumulative evidence. Git history remains authoritative. |
| `_next()` source-unchanged check followed by synthetic patch application | Real writes need a direct-working-tree branch: compare actual after-state, without applying a result-declared patch. Read-only invocations still require unchanged maintained source. |
| Simulated provider and `apply_fixture_changes()` | Keep deterministic simulation and its existing regression coverage. Its synthetic application machinery does not become the real execution path. |
| Immutable reports, findings, feedback, acceptance and explicit recovery | Preserve. Add observed source changes to every terminal run, including failed runs. |
| Existing web worker and polling/reload mechanism | Extend with bounded progress and safe cancellation. No task queue, database or frontend framework. |

Remove from the future real integration: source-copy construction, candidate manifests as execution workspaces, collection/import of model changes, promotion approval/application journals, per-file write mounts, new-file placeholders, cross-workspace path rewriting, copied-environment reconstruction and tests solely proving those mechanisms. Existing historical artifacts and tests for supported simulation/document-transfer behaviour stay intact. Documentation transfer remains a separate controlled operation where the existing workflow requires it.

Keep repository baselines, per-run change evidence and structured reports. These describe the working tree; they do not form another source history or restore mechanism. Avoid unrelated UI cleanup, package maintenance or general repository-layout support in this increment.

## 3. Persistent repository, environment and role access

Use the registered canonical path directly as Codex's working directory. Do not copy source, create a worktree, change branch or remap repository paths. Repository history, staged/unstaged/untracked context and native instructions remain applicable. Each specialist receives a fresh conversation with explicit approved context while the filesystem persists.

| Specialist | Repository access | Permitted outputs/work |
| --- | --- | --- |
| Planner and plan reviewer | Read-only | Assess source/history, run approved local verification using scratch, return structured reports. |
| Implementer | Repository-directory write | Create, edit, rename and delete source/tests within the approved engineering contract; run local tests. |
| Independent reviewer | Read-only | Inspect actual cumulative working tree and history, verify claims/tests, issue findings. |
| Corrector | Repository-directory write | Correct only selected findings within reviewed scope; no new product scope. |
| Acceptance reviewer | Read-only | Verify requirements, cumulative change and findings; recommend readiness. |
| Documentation specialists | Read-only source by default | Generate/review artifacts through controlled report outputs. Existing separate document transfer remains explicit. |
| Operational specialists | Supplied context only | Guidance and interpretation of owner observations; no infrastructure commands or operational success claims. |

The existing internal `scoped-write` role contract can continue to represent engineering scope for simulation/legacy compatibility. Real requests must separately display `repository_access: write`; they must not present `allowed_paths` as an OS file-write allowlist. Fixed role authority and approved scope remain separate fields.

Use existing venvs, installed dependencies and tools at their real paths. Resolve interpreter/shebang and shared dependency paths during preflight without copying or reinstalling them. Repository-local environment/dependency directories can be read-only carveouts so source-write approval does not permit package installation or alteration of the environment. Read-only specialists use scratch for caches/build outputs. Write roles may use normal in-tree generated outputs when explicitly covered by the local validation plan, keeping maintained source and generated outputs distinguishable.

An external dependency requires an explicit narrow read root in the execution configuration and preview. Include only needed runtime/dependency locations; preserve alias targets where the native mechanism requires them. Do not grant the whole home, personal Codex home, global `/tmp` or another project write access. Such reads do not authorise another registered project as an execution root. An environment requiring unavailable files or network preparation is reported for separate owner preparation, not recreated automatically by the factory.

Retain conservative ordinary-checkout validation initially. Venv/runtime symlinks are runtime dependencies, not source-promotion candidates. Do not relax artifact-path security or follow arbitrary source links to fix environment access. A specifically required unsupported checkout/layout should produce a concrete limitation for review.

## 4. Repository evidence, owner work and scope

### Before an activity and invocation

Record canonical identity, current branch or detached state, HEAD, index state, tracked source hashes and relevant untracked files using existing bounded, side-effect-suppressed Git inspection. Retain the initial activity baseline. Record the approved scope and local test commands/resources separately from actual filesystem authority.

The first restricted write trial should start with no pre-existing owner edits in maintained/untracked source. This is a practical preparation condition, not a request for the factory to clean the repository. If owner changes exist, show them before write approval and let the owner prepare/commit them outside the factory, postpone the activity, or supply an explicitly revised brief adopting identified work as activity input. Do not automatically stash, reset, discard, stage or overwrite it. Read-only assessment can still report on the current dirty tree.

If adopted changes must remain untouched, record their path/hash/provenance and exclude them from the engineering scope. Repository-level writes cannot physically guarantee their preservation. For the initial release, refuse write execution while unrelated protected owner edits remain rather than represent an instruction as a file-level protection. Changes already made by previous approved invocations in the same activity are expected activity work and do not require a clean tree between stages.

Recheck the expected source/Git state immediately before launch. Unexpected owner edits between invocations invalidate the preview and require reconciliation/replanning. Existing locks serialise factory operations. The owner must avoid simultaneous edits or Git operations during a run; these locks do not control unrelated editors or identify the author of concurrent writes.

### During and after execution

The model changes source directly. After all invocation processes stop, compare actual entry/exit state, file types and relevant paths. Retain changed paths with before/after hashes, additions/deletions and evidence of renames where available. Keep before/after Git diffs against the unchanged activity HEAD and include relevant untracked source content in bounded evidence. These normal evidence records permit per-run comparison without a copied source tree, temporary index, automatic Git checkpoint or custom patch-replay engine.

The cumulative view includes initial owner-input provenance, all accepted activity changes, current dirty files and the final Git diff/state. Git history and the actual repository remain authoritative. Do not store or hash an entire venv/package cache on every invocation. Track declared environment/dependency identity and exceptions separately. Ignored build output is not silently treated as reviewed source, and ignored paths must not be used to hide a maintained-source change. Use the existing Git ignore information and a small explicit output/dependency classification; stop if attribution is unsafe.

For read-only stages, maintained source/Git changes are a boundary violation. For write stages, compare the observed delta with the approved plan and selected correction findings. Repository write permission deliberately allows an out-of-scope source edit technically. If one occurs, **it is already in the working tree**: block workflow progression, preserve the change and evidence, and require an owner decision. Do not describe it as an unapplied candidate that was safely rejected.

Owner recovery can revise scope/replan, request a separately approved correction or abandon. Any owner-made repair or externally committed baseline must be explicitly reconciled with provenance before another invocation. Do not silently adopt unexpected source or Git state. An unchanged resulting file cannot prove that a prohibited transient edit never occurred; acceptance relies on observed evidence, engineering instructions and independent review, not a universal filesystem audit service.

## 5. Git authority and enforcement boundaries

Allow necessary local Git reads: status, diff, history, branch/commit identity and relevant tracked/untracked inspection. Use controlled Git environment/defaults (`GIT_OPTIONAL_LOCKS=0`, disabled global/system config and prompts, no lazy fetch, no external diff/textconv, controlled pager/hooks/fsmonitor) for maintained controller reads and documented agent investigation commands. Inspect unsafe repository configuration before execution using the existing conservative reader. Do not globally loosen `safe_path()` to expose Git metadata through artifact endpoints.

Mount/grant `.git` readable but not writable for every role. Test that its parent directory's write grant cannot rename, remove or replace that protection. Protect the current ordinary repository's HEAD, index, config, refs and object storage. Native Codex describes metadata carveouts under writable roots, and the 0.177.1 source includes them; directory-write enforcement with Git inspection still requires the revised B1 probe. [Versioned metadata protection](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/protocol/src/permissions.rs).

Staging, commits, branch changes, pushes, merges, resets, deployment and publication are unauthorised. Metadata immutability and denied network enforce important parts of this rule. Native command-refusal rules may add defence where supported and verified, but a command-name filter is not the primary boundary.

There is a material semantic limit: working-tree-only `git restore`/checkout actions and arbitrary interpreter rewrites can change source without changing Git metadata. Repository-directory write authority cannot both permit general source editing and physically distinguish every equivalent destructive operation by intent. Prohibit those operations in the engineering contract and stop on unexpected results; do not claim that `.git` read-only prevents them all. The owner decision explicitly calls for separating technical enforcement from instructions and after-state checks. A universal pre-execution semantic Git ban would be a different unresolved requirement, not a reason to build a custom broker silently.

New nested repositories in maintained source are also unexpected layout changes, not authorised by a source-write approval. Protecting the registered repository's metadata must not be presented as a global prohibition on creating any Git-shaped files in an otherwise writable directory. Only explicitly approved disposable test fixtures may need their own local Git history.

| Control | Enforcement category |
| --- | --- |
| Outside-root/credential/private-record access, Git metadata writes, network, read-only source | Native sandbox/tool restrictions, to be verified with actual denial tests. |
| Provider/project eligibility, approvals, selected findings, state transitions and closure | Shared trusted controller. |
| Approved source scope, appropriate tests and prohibited working-tree-only commands | Engineering instructions plus observed change comparison and independent review. |
| No unexpected baseline adoption or automatic rollback | Controller recovery policy and explicit owner decision. |

No commit action is part of this integration. The accepted working tree, branch/HEAD and reviewed cumulative diff are presented for a later explicit owner-authorised commit outside the agent invocation. Closure does not imply staging or committing.

## 6. Native execution configuration and authentication

Keep the successful B1 runtime shape: native `:minimal` reads with explicit denials for `/etc`, `/nix/store` and `/run/current-system/sw`, plus exact Codex executable and necessary native helper-area reads. The read-only result demonstrates this shape on the tested host. Do not return to enumerating merged-`/usr` aliases or add an outer wrapper to solve the obsolete exact-file failure.

The proposed **directory-write** profile is the following semantic configuration, with actual paths generated and bound in the preview. It is not claimed to have passed a write trial:

```toml
[permissions.factory-write.filesystem]
":minimal" = "read"
"/etc" = "deny"
"/nix/store" = "deny"
"/run/current-system/sw" = "deny"
"/home/mike/Desktop/apps/dev/factory-test" = "write"
"/home/mike/Desktop/apps/dev/factory-test/.git" = "read"
# Existing environment, if present and validated:
"/home/mike/Desktop/apps/dev/factory-test/.venv" = "read"
# Generated exact runtime/helper/dependency read paths and per-run scratch write.

[permissions.factory-write.network]
enabled = false
```

The read-only variant grants the repository `read`. Operational guidance omits repository access and action tools. Keep native protected governance/configuration paths protected, and deny sensitive repository subtrees such as credentials rather than relying on prompt text. A required sensitive/unsafe repository layout blocks the trial. Source scope is not translated into file mounts. Native profiles and older `--sandbox` settings do not compose normally; use one verified profile mechanism. [Official profile configuration](https://learn.chatgpt.com/docs/permissions).

The provider uses the existing ChatGPT login through native Codex storage. The harness must not parse, copy, report or expose tokens or provide API-key/API-billing fallback. Provider access to native auth is distinct from agent-tool access. Strip unrelated environment secrets, agent sockets and inherited descriptors; use a scratch tool HOME and explicit runtime/venv paths. Do not break native authentication by replacing the trusted provider's auth home with the tool HOME. Native helper paths required in that home receive narrow read grants only; authentication files and activity records remain outside tool grants.

Use `--ignore-user-config` and `--ignore-rules`, plus a verified controlled effective configuration disabling inherited hooks, MCP/apps/plugins, hosted search, remote execution, internal delegation and unnecessary tools. Suppress project-local executable configuration through supported native loading/trust controls without discarding applicable repository engineering instructions. These flags alone do not prove complete suppression. Verify managed/account layers and actual tool inventory before authenticated execution. Do not introduce a custom config loader or another isolation layer speculatively.

Proposed exec argument sequence, using `shell=False` and a bounded stdin prompt:

```text
<resolved-codex-binary> --ask-for-approval never exec
  --ignore-user-config --ignore-rules --strict-config --ephemeral
  --cd /home/mike/Desktop/apps/dev/factory-test
  --model <resolved-model>
  -c model_reasoning_effort="<resolved-effort>"
  -c default_permissions="<role-profile>"
  -c <generated-full-permission-table>
  <verified-controlled-tool/configuration-overrides>
  --output-schema <trusted-transport>/schema.json
  --output-last-message <trusted-transport>/final.json
  --color never --json -
```

Each override is one literal TOML argv value. Use whole tables for quoted paths rather than dotted filename keys. The ordinary repository requires neither `--skip-git-repo-check` nor `--worktree`. External read dependencies use profile grants, not `--add-dir` writable expansion. No `--trust`, automatic approval escalation, unrestricted mode, resume/fork/remote/cloud or sandbox bypass. Fresh exec processes receive explicit role, brief, policies, current reports/findings and the real source/Git context. The exact controlled override manifest remains a required implementation verification result, not an invented turnkey claim.

## 7. Controller sequence, results and failure handling

```text
Select stage/provider/model/effort
  -> validate factory-test eligibility, source/Git/environment and accepted capability
  -> preview exact request and receive single-use owner approval
  -> recheck inputs and persist approval/running record
  -> fresh bounded Codex process operates in the registered working tree
  -> report sanitised progress while source changes remain visible there
  -> stop/reap processes and capture actual after-state on every outcome
  -> validate transport, reports/findings, Git/source boundary and scope compliance
  -> record success or block with partial-change evidence
  -> STOP; another stage requires another owner approval
```

Retain the structured stage schema and controller-owned transitions. Reports, findings, resolutions and planning scope remain untrusted input. Validate exact output names, required/unknown fields, strict types, duplicate keys/IDs, safe paths and bounded content, then apply existing findings/readiness checks. Real results cannot declare authoritative source patches or source application. Run `changed_paths` comes from repository observation, not the model's list. A valid final response plus zero process exit is necessary but insufficient for success.

Classify authentication/configuration/provider errors, invalid/missing output, output overflow, timeout, cancellation, unexpected exit, source/Git violation and interruption. Preserve available partial usage, events and actual changes. Invalid JSON or a failed process does not mean the repository is unchanged. Capture after-state in terminal/finally handling, including failures before response decoding completes. If inspection itself fails, mark source state unknown and require reconciliation.

Use a bounded subprocess supervisor, drain both pipes, enforce wall-clock/output limits and terminate the whole native execution boundary and descendants before final inspection. Cancellation must not depend on obtaining the workflow lock held by the run. A process group alone must not be claimed to clean up detached children without evidence. Persist running state before spawning and reconcile interrupted records using live process identity rather than a stale PID.

No automatic retry, next invocation, rollback, reset or source repair. Partial files and failed tests remain in the persistent tree for owner inspection. Recovery resumes only after an explicit source/Git reconciliation and a fresh approval. Read-only violations and Git metadata drift block success regardless of model recommendation.

## 8. Models, approvals, monitoring and evidence

Retain factory defaults, optional specialist defaults and per-invocation overrides. Resolve **invocation → specialist → factory** with visible provenance. Keep settings outside role/policy Markdown and separate from authority. Existing null project fields remain compatible; any non-null legacy values require explicit visible reconciliation, not an undocumented fourth default layer. Invocation overrides never save new defaults.

The preferred starting setting remains `gpt-6.1-sol` with `medium`, previously observed in the installed bundled catalog. Account availability is not inferred from that listing. Maintain a small versioned local catalog of allowed identifiers and per-model efforts with discovery/verification provenance. Unsupported/unavailable selections fail clearly. No model/provider/effort substitution. Record requested and reported actual values separately, with null for unavailable metadata; unexpected reported rerouting prevents silent successful progression.

Extend the existing approval digest with provider/executable identity, resolved model/effort/provenance, configuration revision and effective profile/tool/environment/dependency grants, repository identity/branch/HEAD/index/source baseline, approved scope/findings, tests/resources, outputs/schema and execution bounds. Actual authority must visibly say repository read or repository write. Retain monotonic approval/configuration revisions and recheck all meaningful inputs after confirmation. A changed input requires a new preview; changing model never broadens authority.

The CLI retains preview, explicit TTY approval and provider selection, adding invocation model/effort controls. The UI replaces its hardcoded simulated backend in both preview and execution with the same bound provider/settings. It still uses one worker, current controls and single-use tickets. Show provider eligibility errors from the controller as well as disabling inappropriate UI selections. Do not offer real execution on another registered project, even through forged direct controller requests.

Extend existing local polling with a small trusted progress projection showing role/stage, provider, requested model/effort, start and elapsed time, state, bounded sanitised events, available usage and terminal outcome. Reads must not call `Harness.state()` in a way that marks a live worker interrupted. Keep state mutations serialised, while cancellation/progress remain available during the run. Preserve existing loopback, Host/Origin/session/CSRF controls. No extra service or transport is needed.

Retain immutable approved requests, schemas/configuration digests, sanitised bounded JSONL/error summaries, structured results, before/after repository evidence, cumulative diffs, actual validation commands/results, usage and duration. Keep run outcome separate from reviewer recommendation and owner acceptance. Do not retain token contents, whole environments, raw reasoning or unnecessary raw tool payloads. Existing private reports stay outside the target and are not writable by agent commands. Controlled stdout/final-message transport supplies document artifacts without granting access to the private activity store.

## 9. Revised implementation sequence and gates

| Phase | Necessary work | Exit condition |
| --- | --- | --- |
| A — native directory-write feasibility | Adapt the existing credential-free verification to one persistent disposable Git root, repository-directory writes, `.git` protection, existing venv/dependency reads and normal CRUD/tests. Preserve the successful read-only evidence. | Revised B1 write capability passes in the supported owner terminal; failures identify a specific boundary gap. No authenticated calls. |
| B — provider and direct-tree controller | Complete existing adapter, supervised execution, strict parsing, role/effective configuration, before/after handling on all outcomes, fixed factory-test restriction and approval binding. Preserve simulation. | Gate 1 fake-subprocess/controller tests pass. No candidate/promotion subsystem. |
| C — usable interfaces/configuration | Factory/specialist/invocation settings, provider selectors, progress/cancellation, failure/recovery presentation and normal onboarding. | Applicable maintained CLI/UI regressions and full source suite pass; independent review confirms Gate 2 boundary evidence and workflow integrity. |
| D — explicit authenticated acceptance | Owner-authorised read-only trial, then direct write trial, then genuine UI engineering workflow, each invocation separately approved. | Gates 3–5 accepted with actual working-tree evidence and final owner closure. Other projects stay blocked. |

Likely changes remain in `backends.py`, `workflow.py`, `repository.py`, `process.py`, CLI/web/templates and existing tests. A small supervisor/configuration module is justified only by cohesive code size. Update affected agent/security/onboarding wording in the later implementation, triggering existing process-baseline reapproval where required. Preserve historical role text, approvals and run records rather than silently migrating their authority meanings.

### Verification gates

| Gate | Required evidence |
| --- | --- |
| 1 — offline implementation | Fake subprocesses cover argv/stdin/configuration, overrides and authority independence, approval staleness/replay, schema/events/errors, unavailable models/authentication failures, timeouts/cancellation/cleanup, persistent source changes on failed runs, scope violation and owner reconciliation. Unauthorised project selection launches no process. All three simulated workflows remain deterministic. |
| 2 — native local boundary | Retain B1 read-only results and prove directory CRUD/atomic replacement, local venv/tests, read-only Git inspection, immutable Git metadata, private-file/credential and network denial, relevant tool routes, aliases/hardlinks, descendants and environment/configuration suppression. Use synthetic fixtures; no real secret or live infrastructure test. Installed software or successful config parsing alone does not pass. |
| 3 — authenticated read-only | After independent review and explicit owner authorisation, one fresh read-only factory-test invocation verifies native ChatGPT authentication, selected model/effort reporting, structured output/progress and unchanged maintained source/Git state. No automatic retry. |
| 4 — direct repository write | After read-only acceptance, explicitly approve a small real source/test change in factory-test. Verify source CRUD, useful local validation, observed/cumulative diff and unchanged branch/HEAD/index. Failure leaves visible changes and blocks. There is no promotion step. |
| 5 — complete engineering workflow | Through the UI, approve planning, plan review, implementation, independent review, selected corrections if genuine findings require them, acceptance and owner closure. Present the accepted working tree for a later separately authorised commit. No scripted model output, invented findings or forced correction cycle. |

Use the existing `python -m pytest` entry point after implementation, with focused tests added to existing modules. Keep authenticated trials explicit and outside the unattended suite. Boundary skips block the affected gate; a known nested-runner startup failure is not a reason to weaken host settings. Owner-terminal verification is the demonstrated route. Exact-file mount failures, candidate-copy fidelity and promotion journals are removed from the real integration acceptance criteria. Keep relevant tests for existing simulated source application and separate documentation transfer.

## 10. Genuine remaining blockers and material limits

1. **Native directory-write plus Git immutability has not yet been executed.** Read-only success does not prove this combination. The obsolete exact-file panic does not establish a directory-write failure. Resolve this first with the revised credential-free probe.
2. **Effective real exec configuration and auth/tool separation remain unverified.** Standalone `sandbox -P` evidence does not establish account/managed/project loading or every model-facing route. Establish native restrictions and a minimal usable tool inventory before authenticated engineering execution. No new outer layer is selected.
3. **Practical environment/Git-read compatibility needs proof.** Existing venv/runtime aliases, approved external dependencies, source-output behaviour and safe Git commands must work within the restricted profile. Require concrete failing commands before adding access; no speculative whole-home/configuration grants.
4. **Supervision and recovery need ordinary implementation evidence.** Current code has no live supervisor, valid real-response handling or accurate direct-write failure state. UI/configuration work is normal delivery work, not an argument for another architecture.
5. **Account model/auth availability remains a later live gate.** Native login status and bundled model identifiers do not verify the authenticated trial. Report failures without billing/model fallback.

Repository-wide writes deliberately shift source-scope protection from per-file denial to engineering control and after-state review. Mistakes can affect maintained files before detection. Clean initial owner work, bounded invocations, explicit scope, normal Git evidence, independent review and owner reconciliation are the proportionate controls selected by this decision. No guarantee of invisible edits, malicious same-user isolation, concurrency attribution or automatic recovery is made.

## 11. Revised CDX requirements traceability

The following is the effective CDX-001–020 interpretation for v0.2. The owner decision supersedes candidate/exact-file clauses in CDX-004, 005 and 012 and updates their verification implications. It does not relax repository eligibility, human approvals, credential/network boundaries or Git authority.

| ID | Effective requirement / revision | Plan and acceptance |
| --- | --- | --- |
| CDX-001 | Complete the existing Codex provider with bounded non-interactive role instructions, structured outcomes and existing contracts. | §§2, 6–7; Gates 1, 3 |
| CDX-002 | Reuse native ChatGPT login; isolate it from agent commands, with no token parsing or API fallback. | §6; Gates 2–3 |
| CDX-003 | Permit real execution only for canonical factory-test with existing fixture registration and valid marker, rechecked at use. | §§1, 8; Gates 1–3 |
| CDX-004 | **Revised:** read-only investigation/review; repository-directory write for implementation/correction; controlled docs and context-only operations. Scope is an engineering contract. | §§3–5; Gates 1–2, 4 |
| CDX-005 | **Revised:** native host/repository/role isolation using the real workspace and approved environment/dependencies, without per-invocation source copies or exact-file source grants. | §§3, 6; Gate 2 |
| CDX-006 | Separate provider traffic from restricted tools; prevent external actions and unauthorised Git metadata operations. Retain explicit instruction/post-check limits for source-only command effects. | §§5–6; Gate 2 |
| CDX-007 | Validate structured reports/findings and capture events/errors/duration/usage plus observed working-tree evidence. | §§4, 7–8; Gates 1, 3–4 |
| CDX-008 | Fresh independent sessions with explicit context and no inherited tools/configuration broadening authority. Filesystem persistence is intentional. | §§3, 6; Gates 1–3 |
| CDX-009 | Simulated and restricted Codex selection in CLI/UI, enforced by the controller for every project. | §8; Gates 1, 5 |
| CDX-010 | Useful bounded local progress: role/stage/provider/model/effort/timing/state/events/usage/outcome. | §8; Gates 1, 3, 5 |
| CDX-011 | Failure/interruption/cancellation preserve evidence and direct source changes, block progression and require explicit recovery; no retry or rollback. | §7; Gates 1–2 |
| CDX-012 | **Replaced:** work directly in the persistent repository; record entry/exit/cumulative Git/source state, protect owner-input baseline and detect unexpected scope changes. Remove collection/synchronisation/promotion. | §§4–5; Gates 1–2, 4 |
| CDX-013 | Genuine complete engineering task in factory-test through UI, ending with owner-accepted working tree; no demonstration during design revision. | §9; Gate 5 |
| CDX-014 | Nexus N3 Core and every other registered execution root remain blocked pending separate owner expansion and acceptance. | §§1, 8; Gate 1 negative cases |
| CDX-015 | Configurable factory model/effort defaults; preferred gpt-6.1-sol/medium subject to actual account availability. | §8; Gates 1, 3 |
| CDX-016 | Optional specialist model/effort defaults remain separate from process responsibility and authority. | §§3, 8; Gate 1 |
| CDX-017 | Per-invocation UI/CLI overrides apply only to that invocation and do not save defaults. | §8; Gate 1 |
| CDX-018 | Bind provider, resolved model/effort, effective execution settings, real repository baseline/scope and revisions to approval. | §8; Gate 1 |
| CDX-019 | Record requested/reported actual configuration, duration, available usage and outcome; unknown values remain unknown, including failures. | §§7–8; Gates 1, 3–5 |
| CDX-020 | Validate reviewed identifiers/efforts and availability provenance; unsupported choices fail without substitution. | §8; Gates 1, 3 |

## 12. Review and approval request

Approve implementation of this persistent-repository design and revised sequence after reviewing the boundary between technical confinement and engineering scope checks. No reconfirmation of the architectural direction or authorised repository is needed. The key next evidence is native directory-write/Git protection, not more candidate machinery.

All original plans/reports and B1 diagnostics remain unchanged. The separate decision record and B1 revision preserve the new authority and actual evidence without rewriting history. This revision does not approve authenticated trials, source modifications to registered projects, Git mutations or real provider enablement. Stop here for owner review.
