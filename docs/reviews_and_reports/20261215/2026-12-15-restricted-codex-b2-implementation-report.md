# Restricted Codex B2 implementation report

15 December 2026 · B2 implementation and offline verification · Live execution disabled

## 1. Executive implementation summary

B2 completes the existing `CodexBackend`'s internal native transport and adds a
shared-controller path for observing genuine direct-working-tree execution.
Factory/specialist/invocation configuration, approval binding, bounded subprocess
supervision, strict result validation, failure evidence, progress/cancellation and
explicit repository reconciliation are implemented. The simulated workflows and
their existing patch-application mechanism remain available.

The persistent registered repository is the engineering workspace. There is no
candidate workspace, source copying/promotion, exact-file source-write enforcement,
environment reconstruction, custom sandbox, command broker or isolation service.
Two cohesive modules separate settings/native configuration from subprocess
supervision; workflow authority remains in the existing controller.

The public `CodexBackend.run()` guard is unconditional. No live switch, authenticated
agent, login/status/retry call, operational guide execution, registered-target edit,
commit, push, merge, PR or deployment occurred. Fake execution tests use disposable
local fixtures exclusively. The installed Codex executable/package were inspected
as files; the executable was never launched during B2.

Governing authority: implementation plan v0.2, owner decision CDX-ADR-001, revised
B1 design and the owner's explicit B2 implementation instruction. Root AGENTS.md,
requirements v0.6, initial implementation plan, policies, agent definitions and
workflow contracts were reviewed. Historical reports, diagnostic results and
existing private activity records were preserved. No independent review or
complete authenticated acceptance is claimed by this implementation report.

## 2. Recorded B1 verification evidence

The owner reported running:

```text
python3 engineering-harness/docs/diagnostics/codex_b1_probe.py
```

B2 inspected the existing `/tmp/n3-codex-b1-bs9amnmi/results.json`:

```text
SHA-256 23088aa228f7ad9ae0e9a6308c50cb7384c3c1a5ceb2ac86bae8265ddfbfd644
status: repository-command-probes-passed
runtime_strategy: native-minimal-with-subtree-denials
```

| Phase | Exit | Matching checks | Git unchanged | Source unchanged | Venv unchanged |
| --- | --- | --- | --- | --- | --- |
| readonly-before | 0 | 31 / 31 | yes | yes | yes |
| write | 0 | 44 / 44 | yes | no, expected | yes |
| readonly-after | 0 | 36 / 36 | yes | yes | yes |

Both startup smokes exited zero; every substantive phase recorded no failed checks.
The synthetic host-listener positive control passed. All seven host-side private
sentinels remained unchanged. Observed writes included source/test creation and
modification, deletion, rename, same-directory atomic replacement and permitted
cache creation. The next read-only phase saw those persistent results and ran
local tests through the unchanged prepared venv. Git inspection succeeded; metadata
writes, staging/commit, branch changes, replacement and directory removal/rename
were refused.

The maintained B1 repository-verification document now records these observations
as an additive owner-result section. Earlier restricted-runner startup failures
remain historical evidence. No obsolete exact-file investigation was repeated.
Successful native **command probes** remain distinct from authenticated exec/tool
acceptance, which is outstanding.

## 3. Provider and native configuration mechanisms

The existing provider contract remains `run(request)`. The internal `_transport`
constructs an explicit argv with `shell=False` through standard `Popen`, sends one
bounded stdin prompt, requests JSONL events and a JSON-schema final response, and
uses a fresh `exec --ephemeral` process. Public `run` stays guarded; tests override
it only in a local test subclass with a trusted fake package/executable.

The native argv includes approval `never`, `exec`, `--ignore-user-config`,
`--ignore-rules`, `--strict-config`, `--ephemeral`, `--cd`, explicit model and TOML
configuration values, schema/final transport paths, `--color never`, `--json` and
stdin `-`. It does not use a shell, resume, fork, worktree, trust, skip-repository,
unrestricted-execution, add-directory or older sandbox flags. Historical
`candidate_*` fixture protocol helpers are retained for existing offline tests;
they are not used by native transport.

Executable identity includes canonical path, SHA-256, device/inode and local
`codex-package.json` hash. The manifest must identify version 0.177.1 and entrypoint
`bin/codex`. Identity is bound at preview, rechecked after approval and checked
again before transport. No version is inferred from account availability.

Role permissions use B1's native named-profile mechanism: `:minimal` reads;
whole-subtree denials for `/etc`, `/nix/store`, `/run/current-system/sw`; exact CLI
and helper-area reads; repository read or directory write; read-only `.git` and
existing `.venv`, `venv`, `node_modules`; narrow approved dependency reads; scratch
writes; disabled command networking. Context-only guidance omits repository tool
grants and disables the shell feature. Reports travel through structured output,
without a private activity-store grant. Scope paths are engineering contracts,
not per-file writable mounts.

Provider environment and tool environment are separate explicit allowlists. Native
ChatGPT storage remains at the owner's normal `.codex` location; its contents are
never opened/copied by the harness. No API key, alternative billing, credential
fallback, automatic login or authentication retry exists. Provider subprocesses
inherit no arbitrary environment variables or open descriptors. Tool HOME is
scratch, with controlled Git defaults and redirected-cache instructions.

The intended suppression manifest sets native ChatGPT/OpenAI selection, disabled
hosted search, no inherited shell environment, empty MCP/hook tables, disabled app
defaults and disabled optional app/plugin/hook/image/delegation/snapshot features.
Applicable repository engineering instructions are retained. The generated full
TOML table syntax and argv are independently checked offline. **This is not a
verified effective authenticated configuration.** Native merge/loading behaviour,
strict acceptance of every optional override and actual tool inventory remain
Gate 2 blockers. Empty tables must not be assumed to erase all inherited entries.
No unknown setting is silently retried, removed or weakened.

## 4. Direct-working-tree controller changes

Shared enforcement checks fixture registration, marker, canonical repository root
and the fixed factory-test path before preview/launch. A valid marker elsewhere
never authorises execution. This rejects Nexus N3 Core and every other repository.
Tests monkeypatch that fixed constant to their own disposable roots; no production
configuration option changes it.

Approved requests record ordinary branch/HEAD/index/source state plus native
repository device/inode, bounded full Git metadata hashes and relevant ignored
source. The controller checks expected activity state and all approved inputs
again after confirmation. It accepts known changes from previous successful
activity stages; it imposes no clean-tree requirement between those stages.
Initial protected owner edits prevent native writes.

After supervised termination, the controller observes actual source, classifies
additions/modifications/deletions and unambiguous exact-content renames, compares
Git/root identity and engineering scope, and retains per-run and cumulative
changes. It never applies a real model's `changes` mapping. Tracked cumulative
text diffs use controlled Git reads; added/untracked/ignored source has hashes,
sizes, modes and change classifications. The actual tree remains authoritative.

Read-only edits, metadata/root changes, out-of-scope writes and invalid results
block progression. Partial edits remain in place. Unsafe/uninspectable state is
recorded as unknown. No restore/reset/stash, source repair or automatic baseline
adoption is performed. Ignored build output is not silently treated as accepted
source; unsupported unsafe layouts or inspection bounds block the invocation.

## 5. Model and reasoning configuration

`configuration.py` provides validated versioned settings with fieldwise precedence:
invocation override → specialist default → factory default. Initial factory
preference is `gpt-6.1-sol` / `medium`. Invocation overrides never save defaults.
Factory/specialist saves require the expected revision under the controller guard.
A local settings JSON file is created only by an explicit settings save.

B2 inspected the installed 0.177.1 binary's bundled `gpt-6.1-sol` metadata. Supported
efforts are `low`, `medium`, `high`, `xhigh`, `max`, `ultra`; the reviewed catalog
records these per model and marks account availability unknown. Unsupported model,
effort or combination is rejected without substitution. Automatic-delegation
capabilities described by model metadata do not expand specialist authority; the
actual disabled-delegation/tool surface still needs native acceptance. Only the
reviewed identifier is initially admitted to the catalog.

Requests retain settings/catalog/configuration revisions, digests and per-field
provenance. Non-null legacy project model/effort fields are explicitly refused
pending owner reconciliation into these settings, avoiding an undocumented fourth
precedence layer. Changing model does not affect the fixed stage authority.
Reported actual model/effort are recorded separately when supplied by execution
events; unavailable fields remain null, and unexpected reported values block.

## 6. Approval and execution authority enforcement

The approval digest includes provider identity, executable/package identity,
resolved model/effort/provenance, configuration revision, complete native profile,
resource identities, controlled environments, role/authority, repository identity
and snapshots, engineering scope/selected findings, requirements/context/prior
reports, tests/resources, execution bounds and output schema. Changes require a
new preview. Existing monotonic approval versions and UI single-use ticket rules
remain; no plan-review, findings, acceptance or closure gate is weakened.

Native permission profiles are built from fixed specialist contracts, independently
of model choice. Source-scope compliance is checked after execution, not claimed
as per-file kernel isolation. Read-only Git metadata cannot prohibit every
working-tree-only rewrite by intent. Git mutation and destructive restoration
commands remain forbidden in instructions as well as subject to observed evidence.
The trusted controller never performs them.

## 7. Evidence, supervision and recovery

The Linux-only, short-lived supervisor is a subprocess implementation detail, not
an isolation service. It enables subreaping and parent-death signalling before
starting the CLI. Nonblocking stdin/stdout/stderr share one wall-clock deadline;
combined pipe output and final-response sizes are bounded. Timeout, cancellation,
authentication/configuration/provider errors, invalid/incomplete events, output
limits, unexpected exits and unknown cleanup are classified. No retry occurs.

The supervisor kills/reaps descendants, including detached orphaned children,
before returning terminal evidence. pidfd signalling plus process start-time
identity checks avoid signalling a reused PID. Controller-parent death triggers
supervisor cleanup. Failure to establish termination prevents source-state claims
and further successful execution; an externally killed supervisor can leave
unknown descendants requiring explicit owner verification.

Retained evidence includes approved request/configuration/schema, validated result,
classified transport/controller/engineering outcomes, elapsed time, byte counts,
bounded projected event types, available integer token usage, reported model/effort,
before/after repository state, cumulative diff/change evidence and failure reason.
Raw stderr, tool payloads and reasoning text are discarded. Unknown metadata stays
unknown. Final-message transport files are removed after handling; private job
input is removed on normal supervisor return. A catastrophic coordinator failure
may leave its private job file containing already-approved inputs, not credentials.

Interrupted running records consult live supervisor identity and terminal evidence,
record interruption, and block. Generic resume/replan cannot bypass repository
reconciliation. Recovery previews bind the observed repository, current revision
and cleanup evidence. `reconcile` records an explicit owner reason, rejects stale
previews and live supervisors, adopts observed state with provenance and restarts
planning. Unknown cleanup additionally requires explicit owner confirmation that
all invocation processes stopped. No automatic repair or next stage occurs.

## 8. Changed files and architectural decisions

| Files | Change |
| --- | --- |
| `src/engineering_harness/backends.py` | Existing adapter completion, approval preparation, native transport, strict final validation; live guard retained. |
| `src/engineering_harness/configuration.py` | New cohesive settings/catalog/native-profile/argv responsibility. |
| `src/engineering_harness/execution.py` | New cohesive bounded Linux subprocess/descendant supervision. |
| `src/engineering_harness/workflow.py` | Shared eligibility, extended requests, actual after-state, failure evidence, progress/cancel/reconciliation interfaces. |
| `src/engineering_harness/repository.py` | Fixed native boundary, full bounded Git identity, ignored-source observation and change classification. |
| `src/engineering_harness/storage.py` | Exclude additional credential paths before source observation. |
| `agents/implementer.md`, `agents/corrector.md`, `policies/security.md` | Explain direct-tree authority, engineering scope and retained gates. Existing activities require explicit replan if their process hash differs. |
| `tests/test_execution.py`, `tests/test_approvals.py` | Trusted fake-process verification and stricter prelaunch repository-rejection assertion. |
| `docs/architecture.md`, `docs/onboarding.md`, `README.md` | Maintained B2 architecture/interfaces/verification status. |
| `docs/2026-12-15-restricted-codex-b1-repository-verification.md` | Add owner-observed command-probe result without rewriting earlier evidence. |
| This report | Actual B2 implementation, verification, traceability and limitations. |

No dependency changes, alternative provider architecture, workflow additions,
settings UI, target repository mutation or historical record migration was added.
The supplied harness directory exposes a read-only `.git` directory without usable
checkout metadata; `git status --short` reports “not a git repository”. No application
Git diff or commit is available; changed paths are enumerated above.

## 9. Actual verification commands and results

Verification used the existing Python 3.12.13 virtual environment, pytest 9.2.0 and
maintained tests. Every process called by the new tests is a trusted disposable
Python fake. No native CLI or authenticated model was called.

- `python -m pytest -q`: attempted during implementation; one then-outdated guard
  assertion failed because eligibility now rejects an unauthorised root before
  invocation, and execution subsequently stalled entering HTTP TestClient. The
  assertion was updated to require stricter prelaunch rejection, no invocation
  record, and the unchanged unconditional provider guard. The stalled run was
  interrupted; it is not a full-suite result.
- `python -m pytest -q tests/test_execution.py -k native`: intermediate result
  **17 passed, 3 deselected in 10.35 seconds**.
- `python -m pytest -q tests/test_execution.py -k 'native or parent_death'`:
  intermediate result **20 passed, 3 deselected in 13.35 seconds**.
- `python -m pytest -q --ignore=tests/test_ui.py`: intermediate expanded result
  **74 passed, 1 skipped in 50.22 seconds**. Final-source result is recorded below.
- `python -m pytest -vv tests/test_ui.py::test_stale_preview_and_http_boundary -o faulthandler_timeout=10`:
  stalled in `starlette.testclient.__enter__` / AnyIO blocking-portal startup;
  faulthandler printed the waiting stacks after 10 seconds, before the test body.
  The run was interrupted. A separate local `socketpair()` control succeeded, so
  this report does not attribute that stall to a proven socket-denial cause.

The native Bubblewrap probe skipped with `Failed to create NETLINK_ROUTE socket:
Operation not permitted`. This is missing runner-boundary evidence, not a pass and
not a reason to weaken security. The owner's separate successful B1 record is
retained with its own provenance.

Supported regression result after the expanded tests and configuration/resource changes:
**77 passed, 1 skipped in 45.50 seconds** with
`python -m pytest -q --ignore=tests/test_ui.py`. A subsequent `python -m pytest -q tests/test_execution.py` run passed **32 tests,
with 1 native-boundary skip in 22.41 seconds**, verifying defensive unknown-process
handling. Final focused verification after adding interpreter/dependency preflight
coverage passed **33 tests, with 1 native-boundary skip in 22.26 seconds**, using
`python -m pytest -q tests/test_execution.py`. An intermediate preflight run found that repository
ancestor detection treated the runner's empty protected `.git` placeholder as a
repository; detection now distinguishes actual Git metadata. A subsequent run
exposed a missing synthetic authentication directory in that new test fixture;
the fixture now creates its empty private directory. Neither correction grants
access to real authentication material or changes the fixed execution root.

Normal-terminal verification, from the harness source root with the documented
existing dependencies installed:

```bash
python -m pytest -q
```

This obtains the missing HTTP regressions without live agents. No package install,
security change, target preparation or repeated native B1 probe is prescribed.

## 10. Requirements traceability and remaining work

| Requirements | Implemented B2 evidence / remaining gate |
| --- | --- |
| CDX-001, 007 | Existing adapter, structured response/schema, sanitised events/usage, strict validation and actual observed changes; real CLI compatibility remains authenticated acceptance work. |
| CDX-002, 006, 008 | Native ChatGPT-only configuration, separate environments, ephemeral sessions, suppressed optional capabilities and Git/network restrictions; effective auth/tool/config inventory remains Gate 2. |
| CDX-003, 014 | Fixed canonical factory-test eligibility, registration/marker rechecks; negative disposable-root test launches no Codex. |
| CDX-004, 005, 012 | Role profiles, persistent tree, protected Git/environment resources and before/after/cumulative evidence. Native B1 command probes passed; other model-facing routes remain unaccepted. |
| CDX-009, 010 | Shared provider/configuration/progress/cancellation interfaces provided. Full provider/settings UI and CLI experience deferred to B3. |
| CDX-011 | Failure/partial-edit retention, bounded supervisor, cancellation/parent death, interrupted-state handling and explicit owner reconciliation. |
| CDX-013 | Genuine complete engineering workflow remains later separately authorised Gate 5 work. |
| CDX-015–017, 020 | Versioned factory/specialist/invocation resolution, reviewed per-model effort catalog, no fallback; authenticated account availability unknown. |
| CDX-018, 019 | Expanded approval digest, revisions/provenance, requested/reported configuration, available usage/timing and classified outcomes. |
| Existing approval/review/acceptance/closure requirements | Existing controller regression tests retained; workflow-facing provider contract and simulation remain compatible. Full HTTP regression result still required outside this runner. |

Offline verification covers argv/TOML, precedence, role independence, stale approval,
executable/settings changes, unauthorised roots, valid/malformed/duplicate/unsafe
results, finding resolutions, usage/event projection, incomplete events, reported
model mismatch, timeout, cancellation, parent-death/detached cleanup, source
creation/modification/deletion/rename, previous-stage edits, read-only/scope/Git
violations, partial failures, owner drift and explicit recovery. Existing simulated
engineering, documentation, operational guidance and controller/CLI regressions
remain part of the maintained suite.

## 11. Known limitations and authenticated acceptance requirements

1. Gate 2 remains incomplete: native effective exec configuration, every optional
   override's strict parsing/merge semantics, managed/account/project configuration,
   hooks/MCP/apps/plugins/delegation, code-mode/file/patch/image routes and actual
   tool inventory must be independently established before any authenticated call.
   B1 command-network denial does not prove hosted-tool or provider-network policy.
2. Authentication storage is reused by design without inspection. Actual native
   ChatGPT credential/tool separation, `/proc`/fd/socket routes, relevant aliases
   and hardlinks, account model availability and tool-visible capabilities still
   need separate acceptance. No successful login/provider outcome is fabricated.
3. Repository-level writes can alter out-of-scope source before detection. Locks
   do not control unrelated owner editors or prove authorship. Transient changes
   restored before observation are not universally audited. No malicious-same-user
   isolation or universal command-semantic prevention is claimed.
4. Initial ordinary source snapshots predate native selection; complete native Git
   metadata and ignored-source baselines begin with the first native preview.
   Unsupported links/sensitive layouts/metadata sizes block. Installed environments
   are identity/configuration/interpreter observations plus read-only native grants,
   not full per-run package integrity crawls. External interpreter targets require an explicitly validated dependency read before
   content identity is inspected. Additional runtime helper/interpreter access must
   fail clearly and be reviewed, never broaden automatically.
5. Supervision is Linux-specific (`/proc`, pidfd, subreaper, parent-death signalling).
   The tests prove the exercised detached/parent-death cases, not recovery after
   host loss or an unkillable process. Unknown cleanup blocks and needs owner
   reconciliation; no automatic kill of an unverified stale PID occurs.
6. Untracked change evidence retains hashes/size/mode/classification, not a second
   complete source tree. Exact-content rename hints do not infer edited renames.
   Normal Git and the actual tree remain authoritative.
7. Complete HTTP/UI regression verification remains outstanding due the observed
   TestClient startup stall. No UI, dependency or host changes were made to bypass
   it. B3 interface work, independent review and Gates 3–5 remain separate.

## 12. Interfaces available for B3

- `configuration.settings(home)`, `resolve(settings, role, override)` and
  `save_settings(home, factory, specialists, expected_revision)` under the controller
  guard; strict catalog/effort validation, visible revisions and provenance.
- `CodexBackend(overrides={...}, cancel=<threading.Event>, progress=<callback>)` and
  provider `prepare`; overrides apply only to that invocation. Public `run` remains
  disabled pending separate acceptance/authorisation.
- Shared `Harness.preview` / `next` extended approved request, native eligibility,
  scope/findings and execution evidence. Existing CLI/UI ticket approval mechanisms
  remain the presentation integration points.
- Read-only `Harness.progress` with role/stage/provider/requested configuration and
  sanitised available execution data; `Harness.cancel` independent of the run lock.
- `reconciliation_preview` / `reconcile(..., processes_verified_stopped=...)` for
  explicit, bound owner recovery and replan. No automatic continuation.
- Existing JSON/Markdown run evidence and report links for failure/progress/recovery
  presentation. No new frontend framework, worker service or B3 settings screens.

B2 stops at implementation, supported offline verification and this report. Live
execution remains disabled; later independent acceptance and explicit owner
approval are required before changing that guard.
