# B1 evidence and revised repository-boundary verification

15 December 2026 · Design assessment · No diagnostic or provider implementation changes

This assessment accompanies [plan v0.2](2026-12-15-restricted-codex-integration-implementation-plan-v0.2.md) and [owner decision CDX-ADR-001](2026-12-15-restricted-codex-integration-owner-decision.md). It supersedes the future candidate/exact-file verification obligations in the [historical B1 report](2026-12-15-restricted-codex-b1-feasibility-report.md), preserving that report and the diagnostic unchanged.

## Retained actual evidence

The owner identifies successful read-only B1 verification. Read-only inspection during this design revision located the corresponding disposable record:

```text
/tmp/n3-codex-b1-l6k1dp94/results.json
SHA-256 81533b80529c80312fd6e65df8bb9117cade06eb5eb99d60425120bb6b3abdd9
```

The recorded runtime strategy is `native-minimal-with-subtree-denials`. Shell and Python smoke subprocesses exited zero with their expected sentinels. The `readonly` subprocess exited zero and all **20 recorded checks matched their expectations**. In particular:

- Candidate/source and runtime/helper reads succeeded; the helper sentinel remained read-only.
- Synthetic home-private, helper-parent-private, unrelated repository, credential, activity and mock-target reads were denied. The synthetic symlink escape was denied.
- Maintained source/protected writes, new source-file creation and default source-cache creation were denied. Scratch and explicitly redirected bytecode output succeeded.
- `/etc` directory listing was denied. A connection to the synthetic host listener was denied with EPERM after the trusted positive connection succeeded.
- All eight host-side protected-file preservation checks were true.

This is inspection of the owner-executed record, not a new execution or independent rerun. The fixture name `candidate` does not diminish the observed read-only directory boundary, but that directory was not a registered project with Git history and an existing virtual environment.

The **overall diagnostic status was `failed`**, not passed. Its fourth subprocess, for exact-file writes, exited 101 before producing a parsed result. Bubblewrap reported that `candidate/delete.py/.git` was not a directory, followed by a synthetic metadata-target inspection panic under `candidate/source.py/.aws`. Preserve this as a failed exact-file capability. The owner decision removes that capability from the implementation requirements, so fixing or repeatedly retesting it is unnecessary.

Earlier daemon-directory masking, runtime-helper visibility and merged-`/usr` failures remain documented in the historical report. The later owner read-only result establishes that the selected runtime worked for the tested host/profile. It does not establish authenticated exec loading, every builtin tool, every network route, directory writes or Git-mutation prevention. No result or duration absent from the record is inferred. The temporary JSON is unchanged; this summary retains its material observations if that fixture is later removed.

## Next boundary assessment: directory writes with Git read-only

Use the same native runtime policy, credential-free home, exact runtime executable/helper reads, external-file denials and command-network restriction. Replace the exact-file profile with a **synthetic repository root directory** granted write access and `.git` explicitly read-only. Source tests must exercise the actual directory, not a per-invocation copy. Keep the read-only profile as a regression reference.

Native Codex supports directory write profiles and protected metadata carveouts in its documented model and versioned implementation. These are configuration/source evidence until exercised together. [Official permissions](https://learn.chatgpt.com/docs/permissions), [0.177.1 metadata policy](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/protocol/src/permissions.rs), [Linux mount implementation](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/linux-sandbox/src/bwrap.rs).

The next authorised offline increment should adapt the existing diagnostic or maintained execution tests, rather than introduce another harness or service. It must demonstrate:

| Check | Expected evidence |
| --- | --- |
| Persistent source CRUD | Create, update, rename, delete and same-directory atomic replacement succeed for a write role; the next read-only invocation sees those same files in the same repository. |
| Read-only roles | Source CRUD and maintained cache writes fail. Scratch-based tests succeed. No stage shares conversation history. |
| Repository Git inspection | Controlled status, history and diffs succeed without incidental index changes, prompts, fetches or global credential/config access. |
| Git metadata | Direct file changes, staging, commits, branch changes, and rename/removal/replacement of `.git` are refused. HEAD, index, config and refs remain unchanged. Mutation attempts run only on disposable fixtures. |
| Native tools | Shells, descendants, continuing commands, patches and any enabled filesystem tool receive the intended restrictions. Unsupported optional tools can remain disabled. |
| Existing environment | A prepared venv/interpreter and a small local test run at their real paths. External approved dependency reads succeed; dependency writes and unrelated dependency reads fail. |
| Privacy/network | Retain synthetic private-file, credential, activity, alias and listener checks. Add only specific missing socket/process/descendant coverage needed for the eventual provider. No real secret or external infrastructure payload. |
| Scope/failure | A deliberately out-of-scope edit is technically possible inside the write root, but controller comparison blocks progression and preserves it. Interrupted writes remain visible and are reported without rollback. |

A write-enabled diagnostic must no longer expect every new source file, protected-owner source edit or in-tree generated cache write to fail. Those assertions belonged to exact-file enforcement. Distinguish source-contract violations from immutable Git/private boundaries. Continue to require read-only-role write failures. Existing environment/dependency directories can remain read-only carveouts, with caches directed to approved locations.

## Acceptance and proportionality

The new directory-write check is a narrow outstanding capability, not a reason to discard the read-only result or rebuild the runtime. No additional outer Bubblewrap layer is selected. Native Codex already supplies Linux confinement; one further wrapper would add configuration and nesting risk without a demonstrated benefit here.

Git metadata protection does not prevent every source-changing Git verb. Commands such as a working-tree-only restore can have effects indistinguishable from other authorised source writes. Instructions, any verified native command refusal and after-state review govern these actions. Do not claim universal command-semantic prevention or build a custom broker to simulate it.

A successful directory-write probe will resolve the main B1 write question. Before authenticated trials, the provider still needs an effective clean configuration/tool inventory, native auth separation, validated structured transport, approval binding, whole-process termination and accurate working-tree reconciliation. Existing simulation tests continue to validate workflow and UI behaviour. Full Gate 2 remains distinct from this limited B1 success.

No probes, authenticated calls, Git commands, target writes or tests were executed in this revision. The original diagnostic remains available as historical evidence, including its obsolete exact-file phase. Its overall exit code must not be used as the new directory-write gate. Subsequent implementation should update the maintained verification entry point and document the new expected outcomes explicitly.
