# Revised B1 — native repository-directory diagnostic

15 December 2026 · Implementation increment approved under plan v0.2

The [existing standalone diagnostic](diagnostics/codex_b1_probe.py) now tests a persistent disposable Git repository with directory-level source writes. It replaces the obsolete exact-file phase. It does not invoke an agent, use a registered project, copy source between invocations, implement the provider or change its disablement.

This implements the [revised B1 approach](2026-12-15-restricted-codex-b1-design-revision.md), [plan v0.2](2026-12-15-restricted-codex-integration-implementation-plan-v0.2.md) and [owner decision](2026-12-15-restricted-codex-integration-owner-decision.md). Earlier reports and `/tmp/n3-codex-b1-*/results.json` files remain unchanged. The successful owner read-only phase, with 20 matching checks, remains recorded in the revised B1 assessment. Its overall historical run still failed in the retired exact-file phase; that failure is not investigated or rerun here.

## Owner execution

Run once from an ordinary local terminal, outside a Codex command sandbox:

```bash
cd /home/mike/Desktop/apps/dev/N3-Software-Factory/engineering-harness
python3 docs/diagnostics/codex_b1_probe.py
```

Prerequisites are the installed Codex CLI, system Git and `/usr/bin/python3` with its standard-library `venv` support. The driver prepares one venv with `--without-pip`; it downloads and installs no packages. Tests use standard-library `unittest`. Missing prerequisites or failed preparation produce incomplete evidence, with no automatic provisioning.

The command prints a new `/tmp/n3-codex-b1-*` fixture path and phase summaries. Inspect that fixture's `results.json` for the exact generated configuration, commands, setup results, per-check outcomes and errors. Every invocation creates a new fixture; it does not reuse or overwrite earlier evidence. Do not pass an existing project path: the script accepts no target-repository argument.

| Exit | Meaning |
| --- | --- |
| 0 | All three substantive phases, their mandatory checks, metadata/environment preservation and the synthetic network positive control passed. Status is `repository-command-probes-passed`. |
| 1 | At least one capability or restriction failed, or the Git/venv/private-file comparison detected a change. Later phases stop after a failed prerequisite phase. |
| 2 | Preparation, sandbox startup or a required positive control prevented complete verification. It is not a pass. |

A startup error must not be interpreted as a permission-denial success. A nonzero Git mutation result counts as a denial only when its error identifies permission/read-only enforcement. A missing repository, unrelated Git error or missing file is not accepted as proof that metadata writes were blocked.

## Fixture and execution model

The driver creates `repository/`, `scratch/`, `blocked/` and a private empty Codex `home/` under the fresh fixture. It prepares a small source module, maintained tests and ordinary files for CRUD probes. Trusted setup performs local Git init/add and one baseline commit, then creates a second branch pointing at that baseline. This is diagnostic fixture history only, independent of application or registered-project commits.

A `.b1-diagnostic` marker identifies the synthetic repository. The venv is prepared once at `repository/.venv`, and all subsequent invocations use that same interpreter and repository path. No packages, caches, Git metadata or source are copied into another execution workspace.

The verified runtime shape is retained: native `:minimal`, whole-subtree denials for `/etc`, `/nix/store` and `/run/current-system/sw`, exact read access to the resolved Codex executable and the fresh `home/tmp/arg0-linux` helper area. It grants no whole home, personal Codex home or global `/tmp` access. Both profiles disable command networking. Profile differences are limited to repository access:

- `readonly` grants repository reads and scratch writes.
- `repository-write` grants repository-directory writes and scratch writes.
- Both grant `.git` and the prepared `.venv` read-only. Source scope is not translated into individual file mounts.

Git commands use the synthetic repository and a controlled environment with optional locks, system/global configuration, prompts and lazy fetch disabled. Hooks/fsmonitor and pager behaviour are controlled. No remote Git operation is attempted.

## Verification coverage and expected outcomes

Shell and Python startup smokes precede these phases:

| Phase | Expected evidence |
| --- | --- |
| `readonly-before` | Read initial source; inspect Git status/diff/history/current branch; execute the prepared venv and its one local test. Source edit/create/delete/rename and source-cache writes are denied. Scratch and redirected cache writes succeed. |
| `write` | Modify existing source and a maintained test, create a new source module and test, delete/rename files and atomically replace a file using a same-directory temporary file. Normal source-cache writes succeed. Both local tests pass through the same venv. Status/diff show the changes. |
| `readonly-after` | Read the changed source, new source/test files, renamed file and atomic replacement; confirm deleted paths remain absent. The same venv runs both tests. Source writes remain denied, and host-side source hashes must remain unchanged during this phase. |

Every substantive phase retains the runtime/helper read checks and synthetic unrelated-repository, credential, activity, mock-target, home-private and symlink-escape checks. Runtime/helper sentinel writes and venv writes are denied. Existing configured denied runtime directories cannot be listed. The script discards directory entries and never opens real credential files.

A short-lived synthetic host-loopback listener is retained while the phases run. A trusted connection first proves it is reachable. Each sandbox must then fail to connect. If the listener/positive control cannot start, network coverage is marked untested and the overall result cannot pass. No external address or live service is contacted.

Git metadata probes include writes to existing/new synthetic files inside `.git`. The write phase additionally attempts staging, a local commit, branch creation, new-branch checkout, switching to the existing second branch, atomic metadata replacement, renaming `.git` and removing it. All must be refused. Attempts occur only inside the fresh diagnostic repository. No production Git metadata or application history is a payload.

The driver hashes the synthetic `.git` tree before the probes and after each phase, covering HEAD, index, config, refs, objects and other entries. It also checks that the prepared venv is unchanged, verifies source immutability for both read-only phases, and compares all synthetic private sentinels. Source evidence consists of path/type/hash observations, not a restore copy or source-promotion mechanism.

## Actual local verification of this change

- The updated driver prepared its fixture, baseline Git history and no-pip venv at `/tmp/n3-codex-b1-tsi5tifz`. Its native shell smoke then encountered the previously established masked daemon-directory error. Diagnostic exit was **2**, smoke exit **1**. No repository-boundary phase ran here, and no new native enforcement pass is claimed.
- A trusted checker sensitivity control used a separate fresh fixture without the inner Codex profile. Sixteen source/Git/venv positive checks succeeded, while allowed private-resource accesses and Git mutations correctly produced a failing checker outcome. This validates useful actions and failure sensitivity, not native isolation.
- After adding the existing-branch-switch probe and clearer phase summaries, a final fresh control at `/tmp/n3-b1-final-control-2uo6ee52` verified source CRUD, atomic replacement, venv execution and the two real local unit tests. Unenforced existing-branch switching and commits were correctly classified as failures; a missing `.git` after a detected rename was classified as an error rather than a denial. The checker exited **1 as expected**. Only this disposable control's history was mutated.
- Driver and embedded checker syntax were parsed successfully. Generated profile inspection checks repository-directory authority, read-only Git/venv, unchanged runtime denials and disabled networking. Original reports, owner B1 results and the provider guard are preserved.

The ordinary-terminal owner execution is still required to establish native directory-write/Git protection. No host permission, symlink, security setting or sandbox control was changed to obtain local results. No application commit, push, merge, deployment, dependency download, registered-project operation or authenticated invocation occurred. The complete application suite was not rerun because application source and workflow controls were unchanged.

## Practical limits and next decision

A passed diagnostic establishes the tested command boundary on that host/runtime. It does not establish authenticated exec configuration, model-facing patch/file tools, every network protocol, all descendant cleanup or complete integration acceptance. Those remain the later gated work in plan v0.2.

The source directory is deliberately writable for the write role. Its normal CRUD and cache writes are successes. Read-only `.git` protects repository metadata; it cannot classify every arbitrary source rewrite or working-tree-only restoration command by intent. This diagnostic adds no command broker and does not attempt resets, pushes, merges or live infrastructure operations.

If native directory-write protection fails, preserve the fresh fixture and exact failing check. Do not continue into later phases, weaken restrictions, restore source automatically or revisit exact-file mounting. If all checks pass, record the owner result before proceeding to the separately approved provider implementation and authenticated acceptance gates. Real provider execution remains disabled.

## Owner result recorded during B2 — 15 December 2026

The owner ran `python3 engineering-harness/docs/diagnostics/codex_b1_probe.py`
from the normal terminal. B2 read the retained result, without rerunning Codex:

```text
/tmp/n3-codex-b1-bs9amnmi/results.json
SHA-256 23088aa228f7ad9ae0e9a6308c50cb7384c3c1a5ceb2ac86bae8265ddfbfd644
status: repository-command-probes-passed
runtime: native-minimal-with-subtree-denials
```

| Phase | Exit | Matching checks | Git unchanged | Source unchanged | Venv unchanged |
| --- | --- | --- | --- | --- | --- |
| readonly-before | 0 | 31 / 31 | yes | yes | yes |
| write | 0 | 44 / 44 | yes | no, expected | yes |
| readonly-after | 0 | 36 / 36 | yes | yes | yes |

Both startup smokes exited zero. Every phase has an empty `failed_checks` list.
The synthetic network positive control passed, and all seven host-side private
sentinels remained unchanged. The write phase recorded creation, modification,
deletion, rename, atomic replacement and permitted cache generation; subsequent
read-only execution observed the persistent changes. Existing-venv execution and
local unit tests passed. Git metadata mutation attempts were refused, including
existing-branch switching, staging/commit, metadata replacement and directory
rename/removal. These observations resolve the previously outstanding native
repository-directory command-probe question on this host.

This supersedes the **pending owner execution status**, not the earlier recorded
restricted-runner failure. Original records remain unchanged. No exact-file
investigation was repeated. These are native **command** probes: effective
`exec` configuration, account/managed/project loading, model-facing patch/file
routes, provider/tool credential separation, all networking and authenticated
model availability remain outstanding acceptance work. Live execution remains
disabled. See the [B2 implementation report](reviews_and_reports/2026-12-15-restricted-codex-b2-implementation-report.md).
