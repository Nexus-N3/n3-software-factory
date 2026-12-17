# B2 approved corrections report

15 December 2026 · Implementation and supported offline verification · Live execution disabled

## Result and authority

Implemented the owner-approved corrections to B2-IR-001 through B2-IR-005 in the [independent review](2026-12-15-restricted-codex-b2-independent-review.md), plus bounded controller Git output and environment-enumeration exclusions. Final supported regression verification: **89 passed, 1 deselected in 61.92 seconds**.

The persistent registered repository, native permission profiles, specialist workflows, approvals, independent review, selected-finding controls and owner closure remain the architecture. No B3 UI integration, live-provider enablement or authenticated execution was undertaken. These are implementation-stage correction results, not independent acceptance of the corrections or native execution.

## Findings corrected

| Finding | Implemented correction | Maintained verification |
| --- | --- | --- |
| B2-IR-001 — Recovery ordering | Unknown cleanup prevents repository reconciliation observation. New `confirm_processes_stopped(..., reason)` records the owner's explicit statement, timestamp, run and execution digest before a source preview is permitted. A live supervisor still blocks; changed execution evidence invalidates the statement. The subsequent repository preview and adoption remain digest-bound. | Tests count source observations: zero before confirmation, including rejected preview/reconcile and live-supervisor cases; the first observation follows recorded confirmation. Changed execution evidence requires reconfirmation; changed source invalidates the preview. |
| B2-IR-002 — Drift recovery | Detected source/Git drift blocks the activity, increments the approval version, invalidates plan review/binding and records a reconciliation cause without adopting the observed tree. The existing reconciliation route now supports between-invocation drift without requiring a failed active run. Replan detects native drift itself and cannot silently adopt it. | Complete metadata-drift sequence: rejection, invalidated approval, blocked resume/replan, stale reconciliation rejection, explicit owner adoption, fresh planning/plan review/implementation/review/acceptance. A separate source-drift case verifies direct replan rejection and protected input provenance. |
| B2-IR-003 — Cumulative attribution | The exact initial native entry snapshot is stored in activity state before calling the backend. Success, failure, cancellation, interruption, reconciliation and replan retain it. Reconciliation records later accepted input deltas separately; known owner-input paths remain protected. Unknown authorship is retained as unknown. | The first failing fake invocation creates `partial.py`; later cumulative evidence still includes it after reconciliation and fresh planning/review. A separate owner addition is identified and protected. Tests also cover initial interruption/unknown cleanup, cancellation baseline retention and persisted interrupted-run recovery. |
| B2-IR-004 — Reasoning catalog | Admitted levels are `low`, `medium`, `high`, `xhigh`, `max`; `medium` remains the default. `ultra` is excluded with the automatic-delegation reason in catalog provenance. Catalog provenance revision is 2 and native configuration revision is `codex-0.177.1-b2-2`. | Tests reject `ultra` in factory saves, specialist saves and invocation resolution, retain `max`, verify the default and preserve existing fieldwise precedence/stale-settings/authority tests. No substitution occurs. |
| B2-IR-005 — Prompt proportionality | Codex receives an explicit specialist-context projection instead of the full private request. Full snapshots/index/Git metadata, configuration and approval inputs remain private. Prompt size and SHA-256 are part of the approval request; size is validated before offering approval and size/hash are rechecked in the adapter. | A clean moderate repository with 2,203 files and 27,579 source bytes produces an **8,000-byte prompt**, compared with the review's 2,200,774-byte prompt. The limit remains **2,000,000 bytes**. A large legitimate brief fails before approval callback/run records/state mutation; changing effective prompt construction invalidates approval. |

### Recovery and attribution details

Known successful cleanup permits the existing reconciliation preview directly. Unknown cleanup requires the separate recorded owner stop statement first; neither that method nor a rejected unknown-cleanup preview reads source. Confirmation does not kill a stale PID, claim independent process verification or waive repository approval. Ordinary successful invocations introduce no stop-confirmation/reconciliation action.

`reconcile` records the approved repository preview and reason, clears pending recovery, invalidates plan binding and returns to planning. It does not resolve findings, mark acceptance, close the activity or launch another invocation. Generic resume/replan cannot clear required reconciliation. Existing mandatory gates and per-invocation approvals continue to apply.

The initial native snapshot is the actual first native entry state, rather than a reconstruction merging current post-failure additions into a supposed baseline. The original ordinary activity baseline is retained separately. No historical records are migrated. Tests assert that native state is already persisted when the first backend call begins.

Cumulative evidence continues to show the full current source delta relative to native entry, including explicitly accepted later input. Reconciliation evidence and subsequent requests/change evidence also carry `owner_inputs` provenance. When a reliable stopped terminal observation exists, changes since that observation are presented for explicit owner-input acceptance and those paths remain protected. Following unknown cleanup, the controller does not infer authorship: the input delta is null and attribution is explicitly unknown. Adoption does not erase the original cumulative delta. Initial/pre-existing protected owner work still blocks native write stages under the existing conservative rule.

### Prompt contents and prelaunch handling

The projected prompt includes the objective/requirements, specialist instructions, applicable policies/templates, scope/protected paths, selected findings and reports, project context, feedback, test commands/resources, output contract, requested model/effort, role authority and repository access. Repository context contains root/HEAD/branch/digest, counts and at most 100 dirty paths with a truncation flag. Accepted owner input is summarised by reason/path, without copying private evidence snapshots into the prompt.

The complete private request remains approval-bound, including the effective configuration, resource identities, full source/Git evidence and the prompt hash/byte count. The adapter verifies its reconstructed prompt against that hash. Prompt growth from substantive approved text remains bounded; there is no truncation of requirements/reports or silent increase of the limit.

Deterministic validation failure during request construction creates no invocation approval, run record or reconciliation requirement. Adapter preflight now explicitly distinguishes `process_started: false` from unknown supervision. If an adapter preflight fails without starting execution and the observed tree is unchanged, it leaves an ordinary blocked failure for explicit resume/new approval rather than requiring repository reconciliation. If tree state changed or is unknown, reconciliation still applies. Once supervision starts, missing evidence remains unknown; the no-start exception cannot substitute for cleanup evidence.

## Additional approved corrections

**Bounded controller Git output.** `git_read` now drains stdout/stderr with nonblocking selectors under its existing 15-second deadline. Stdout is capped at 16,000,000 bytes and stderr at 64,000 bytes while reading; at most one excess byte is read to detect overflow, rather than collecting unbounded output and checking afterward. The existing controlled Git environment, config restrictions and allowed exit-code handling remain. On failure it kills the ordinary Git process group, waits with a bounded cleanup timeout and closes pipes.

This is a local change to the trusted Git reader, using the existing supervisor's pipe/deadline pattern. The provider event supervisor is unchanged; Git byte output is not routed through its JSON event protocol. No general subprocess framework or process service was added. Focused tests use trusted fake Git executables producing unlimited stdout or stderr, a sleeping process and normal nonzero output. They verify early size failures, timeout, normal bytes, diagnostics and allowed exits.

**Environment enumeration.** Ignored-file discovery passes Git top-level exclusion pathspecs for `.venv`, `venv` and `node_modules` before collecting ignored entries. The old enumerate-then-discard Python filtering is removed. A test observes Git's returned ignored list, verifies these exclusions, and confirms that arbitrary ignored `generated/maintained.py` remains hashed and its modification detected. A nested `generated/venv/source.py` also remains source. Tracked/unignored source observation is unchanged; arbitrary ignored directories are not classified as disposable outputs. This verifies the Git pathspec/result behaviour, not a filesystem-syscall performance benchmark.

## Changed files

| File | Purpose |
| --- | --- |
| `src/engineering_harness/configuration.py` | Reviewed reasoning allowlist/provenance and native configuration revision. |
| `src/engineering_harness/backends.py` | Projected/bounded/hash-checked prompt and explicit no-start adapter evidence; unconditional public execution guard retained. |
| `src/engineering_harness/repository.py` | Streaming bounded Git reads and ignored-environment pathspec exclusions. |
| `src/engineering_harness/workflow.py` | Drift blocking/recovery, stop-confirmation ordering, entry-baseline persistence, input provenance, prompt approval binding and no-start recovery classification. |
| `tests/test_execution.py` | Focused regressions for all five findings and retained authority/approval/lifecycle behaviour. |
| `tests/test_repository.py` | Output/deadline/exit handling and environment/source-enumeration regressions. |
| `docs/architecture.md` | Current prompt, reasoning, recovery, provenance, Git-read and compatibility contracts. |
| `docs/onboarding.md` | Developer recovery sequence and installed-version implications. |
| This report | Approved corrections, verification and remaining acceptance work. |

No dependency, workflow YAML, specialist/policy definition, B3 application interface screen, provider-enable setting, historical report or historical activity record was changed. The supplied harness directory lacks usable checkout metadata; no application Git diff/commit claim is made. Changes are identified above.

## Actual verification

All tests used the existing local environment and existing pytest fixtures. Fake Codex/Git executables were trusted disposable Python programs. Test Git init/add/commit operations were confined to newly generated `/tmp` fixtures. No registered repository was changed.

| Command/check | Actual result |
| --- | --- |
| `python -m pytest -q tests/test_execution.py tests/test_repository.py -k 'not offline_boundary_probe' -p no:cacheprovider` | Intermediate focused result: **48 passed, 1 deselected in 36.02s**. |
| `python -m pytest -q tests/test_execution.py -k 'prelaunch_failure or initial_interruption' tests/test_repository.py -k 'prelaunch_failure or initial_interruption or git_deadline' -p no:cacheprovider` | Added no-start/interruption and cleanup-bound verification: **3 passed, 48 deselected in 1.51s**. The final `-k` expression selects these three cases. |
| `python -m pytest -q --ignore=tests/test_ui.py -k 'not offline_boundary_probe' -p no:cacheprovider` | Expanded intermediate result: **89 passed, 1 deselected in 61.33s**. |
| Same supported command on final application/test source | **89 passed, 1 deselected in 61.92s**. Repeated after the final reconciliation-preview field name and matching assertion changed. |
| Read moderate-fixture retained request evidence | **2,203 files; 27,579 source bytes; 8,000 prompt bytes; unchanged 2,000,000-byte limit.** |
| Read current executable symlink and versioned package manifests; call `executable_identity` on current path | Current binary is 0.177.4; both 0.177.1/0.177.4 manifests exist; current binary rejected with “Only reviewed Codex CLI 0.177.1 package is supported”. No CLI/agent invocation. |
| Whitespace inspection of changed source/tests/maintained architecture/onboarding | No trailing whitespace found. |

The one deselected test is the existing offline boundary probe. The successful B1 native command matrix and obsolete exact-file investigation were not repeated. The known-stalling HTTP `tests/test_ui.py` module was deliberately excluded and not attempted. These results are a supported subset, not a full-suite or native-isolation pass.

The owner's remaining normal-terminal regression command is:

```bash
python -m pytest -q
```

No dependency installation or host security change is prescribed to obtain that result. Implementation-stage evidence here must remain separate from a later independent correction review, the owner's earlier B1 command results and future authenticated acceptance.

## Proportionality and deferred observations

Corrections reuse existing state, approval versions, evidence directories, repository comparison and lock mechanisms. One explicit stop-confirmation method handles the already-required unknown-process owner statement; it adds no action to ordinary success. Drift recovery reuses reconciliation/replanning rather than creating another workflow. Native baseline persistence adds hashes/identity evidence, not source content copies or a source history system. Prompt projection removes repeated snapshot data from model context while preserving private approval evidence. A redundant successful-completion baseline assignment was removed because baseline persistence now precedes invocation.

The following remain deferred as authorised: repeated ordinary/direct snapshot construction, executable rehashing, duplicate persisted evidence, full Git metadata hashing/current size limits and general generated-output classification. Exclusions remain limited to the three recognised top-level ignored environments. Validation outputs outside them must remain observed and fit approved scope or use scratch. Representative performance will need assessment before N3 Core; this activity makes no large-history/large-environment throughput claim and adds no cache, index, database or optimisation service.

## Codex compatibility and remaining native acceptance blockers

The actual current executable resolves to:

```text
/home/mike/.codex/packages/standalone/releases/0.177.4-x86_64-unknown-linux-musl/bin/codex
```

The separately retained reviewed package is under:

```text
/home/mike/.codex/packages/standalone/releases/0.177.1-x86_64-unknown-linux-musl/
```

The compatibility guard remains restricted to 0.177.1. No path, accepted-version list or authentication setting was broadened. B1's 0.177.1 evidence does not establish 0.177.4 compatibility. A proportionate routine-upgrade policy remains for integration acceptance. Catalog provenance still marks authenticated account availability unknown; bundled model support is not account authorisation or proof of service availability.

Remaining blockers are unchanged in substance: effective native exec override parsing/merge semantics and inherited managed/account/project configuration; actual enabled tool inventory and disabled delegation/optional capabilities; model-facing file/patch/code-mode and other unverified routes; provider authentication versus tool access, relevant `/proc`/fd/socket/alias/hardlink access and network separation; actual structured output/events/metadata and account model availability. These require the separate native acceptance gates, not another repetition of the passed B1 command matrix.

After independent acceptance and explicit owner authority, the later gates remain a read-only factory-test invocation, a bounded direct write trial, and the complete genuine UI engineering workflow. No correction here grants that authority, changes the live guard or establishes those outcomes.

## Interfaces for B3

- Call mutating controller/settings/recovery operations under the existing controller guard. Drift rejection in `preview`/`replan` can now persist a blocked recovery state and invalidate approval before raising; B3 must present that state rather than treating it as an executable preview.
- For unknown cleanup, first obtain explicit owner confirmation and call `confirm_processes_stopped(project, kind, activity, reason)`. It records the confirmation without observing source. Then generate/present `reconciliation_preview(...)`, and call `reconcile(project, kind, activity, preview_digest, reason)` for separately approved adoption. The former inline `processes_verified_stopped` argument is removed. A successful preview has `owner_process_confirmation_required: false`; before confirmation the preview raises with the required method identified.
- Reconciliation previews now include process/confirmation evidence, cause, full private repository observation, cumulative changes and owner-input changes/attribution. Source or execution changes invalidate the bound digest. Known cleanup/between-stage drift need no extra stop-confirmation action.
- Native invocation requests add `prompt_sha256` and `prompt_bytes` and retain complete private evidence. `candidate_prompt` is now the specialist-context projection, while `bounded_prompt` validates the effective transport input. B3 must not rebuild model prompts by serialising private requests.
- The reasoning selector must use the admitted catalog, excluding `ultra`; stored unsupported choices fail visibly without automatic migration/fallback. Existing factory/specialist/invocation precedence and expected-revision saves remain.
- Progress/cancellation, normal per-invocation approval, finding disposition, plan/review/acceptance and owner closure remain shared controller operations. No B3 UI or CLI settings/recovery presentation was implemented here.

The approved correction implementation and supported verification are complete. Independent correction review, owner full-suite results and native acceptance remain separate next decisions; real execution remains unconditionally disabled.
