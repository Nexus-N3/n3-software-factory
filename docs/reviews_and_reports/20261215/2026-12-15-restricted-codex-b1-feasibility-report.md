# Restricted Codex integration B1 — technical feasibility

15 December 2026 · Codex CLI 0.177.1 · Credential-free investigation

## Recommendation

**Proceed with native permission-profile verification in the owner's normal terminal. Keep provider implementation and authenticated trials gated.** The previous startup failure is explained by this runner's existing sandbox. It is not evidence that the owner's host permissions are wrong. Do not repair it with chmod, privileged execution or sandbox bypasses.

No additional outer Bubblewrap boundary is justified by the evidence obtained in B1. Codex's native Linux mechanism already uses Bubblewrap and seccomp. Verify that mechanism before adding another layer. Full execution-boundary acceptance remains incomplete because no inner sandbox command could start in this runner.

The initial B1 assessment proposed replacing the [governing implementation plan](2026-12-15-restricted-codex-integration-implementation-plan.md)'s `:minimal` grant with explicit runtime roots and requiring normal-terminal verification. The subsequent merged-`/usr` investigation in section 9 supersedes that runtime choice: evaluate native `:minimal` with whole-subtree denials for its unwanted extra reads. Its security equivalence remains subject to successful enforcement checks. Existing-file write grants appear supported by versioned source; new-file creation, deletion and atomic replacement have different constraints and require observed results before acceptance.

**Owner follow-up:** the ordinary-terminal rerun passed the previous shared-directory check but failed when Bubblewrap tried to execute a hidden runtime helper. Section 8 records that evidence and the corrected diagnostic runtime grants. Successful owner execution of the corrected diagnostic is still pending.

**Second owner follow-up:** the runtime helper now starts, but Python execution fails. Section 9 traces this to top-level runtime-alias handling and records the native-profile evaluation correction. No inner permission checks have yet been reported successful.

This increment produced this report and a [standalone diagnostic](diagnostics/codex_b1_probe.py). It did not implement the provider, UI or model configuration, invoke an authenticated agent, read authentication token contents, modify registered repositories or activities, install dependencies, commit, push, merge or deploy. `CodexBackend.run()` retains its unconditional disabled-provider exception. The original implementation plan and reports are preserved.

## 1. Cause of the socket-directory failure

The exact-version source identifies the runtime directory as:

```text
canonicalize("/tmp") / ("codex-daemon-" + effective_uid)
```

On this machine that is `/tmp/codex-daemon-1001`. Codex prepares it before constructing the sandbox and requires an ordinary directory owned by the effective user with exact permission bits `0700`. Its location deliberately does not depend on `HOME`, `CODEX_HOME` or `TMPDIR`. It is a privileged app-server rendezvous location that command sandboxes must hide, even when no daemon has started. [Codex 0.177.1 daemon-directory source](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/uds/src/daemon_directory.rs).

Read-only metadata inspection inside this runner returned:

```text
effective UID                           1001
/tmp/codex-daemon-1001 owner UID          1001
/tmp/codex-daemon-1001 permission bits    000
/tmp/codex-daemon-1001 type               directory, not symlink
/run/user/1001 permission bits           0700
```

`/proc/self/mountinfo` contains two read-only tmpfs overlays of `/tmp/codex-daemon-1001`, each with `mode=000,uid=1001,gid=1001`. This is direct evidence of the view presented to this process. It is not a measurement of the underlying directory's ordinary host view.

The nested CLI encounters that masked directory and rejects it before running the requested command. Changing the temporary home cannot change the fixed rendezvous path. `XDG_RUNTIME_DIR=/run/user/1001` is also not the directory implicated in this error. No existing directory, mount or permission was modified. A public upstream issue independently describes the same nesting conflict; the diagnosis here rests on local metadata plus the matching version's source. [Upstream nested-sandbox report](https://github.com/openai/codex/issues/53799).

The initial `strace -f -e trace=%file` attempt was also blocked: `PTRACE_TRACEME` and `PTRACE_SETOPTIONS` returned `Operation not permitted`. It yielded no successful CLI filesystem trace. Further tracing or escalation is unnecessary to identify the masked-directory conflict.

### Normal-terminal execution and minimum environment

`codex sandbox` is the supported credential-free command-execution diagnostic. Run it directly from the owner's normal local terminal, outside any Codex command sandbox. An already-running app-server is not required for this test. Codex itself prepares its reserved rendezvous directory if absent. If the existing host directory is unsafe or namespace startup is denied, stop and retain the error; this report does not authorise changing it.

The supplied diagnostic resolves the installed binary before replacing the child environment. It uses only an explicit system `PATH`, fresh private synthetic `HOME` and `CODEX_HOME`, per-fixture `TMPDIR`, and disabled automatic Python bytecode writing. It inherits no API key, auth home, SSH agent, runtime socket or personal configuration environment. A private config file defines named profiles selected using `sandbox -P NAME`; no login or model request occurs. No `XDG_RUNTIME_DIR` override, host security modification or special privilege is required by this test design. Whether the owner's ordinary host permits the necessary namespaces remains to be measured there.

## 2. Actual commands and results

Installed CLI help and the resolved binary identify the 0.177.1 standalone release. The native sandbox was invoked against fresh synthetic directories, with an empty credential home. The following are observations, not inferred permissions:

| Diagnostic | Actual result | Evidence class |
| --- | --- | --- |
| `codex sandbox -P trial -C <synthetic-candidate> -- /usr/bin/python3 -c 'print(12345)'` | Exit 1; stdout empty; shared-directory `0700` error. | Startup refusal; no inner command executed. |
| Same command with a profile supplied as a whole inline TOML table via `-c` | Exit 1 at the same shared-directory error. | Table accepted sufficiently to reach sandbox construction; no enforcement result. |
| `sandbox -P not-defined ... -- /bin/true` | Exit 1: `default_permissions refers to undefined profile` for `not-defined`. | Named-profile resolution is active. |
| Override `permissions.trial.network.enabled="not-a-boolean"` | Exit 1: invalid string type, expected boolean, in `permissions`. | Configuration type validation. |
| Exact existing-file write rule supplied in a whole inline profile table | Exit 1 at the shared-directory error. | Configuration accepted before startup; exact-file enforcement untested locally. |
| Quoted filename used inside a dotted `-c` key | Rejected after splitting the filename at its dot, producing an invalid filesystem path. | Avoid this override form. Use a whole TOML table or config file with literal path keys. |
| `python3 docs/diagnostics/codex_b1_probe.py` from the application root | Diagnostic exit 2; smoke subprocess exit 1; no `B1_STARTED` sentinel; no per-permission/network checks executed. | Reproducible blocked result. |
| Diagnostic child checker run without the inner Codex profile, against a separate fresh fixture | Child exit 1 as intended. It detected nine unenforced read/write/cache checks. Candidate read, scratch write and redirected-cache controls succeeded. | Diagnostic sensitivity control, not native enforcement. |

The initial B1 smoke invocation resolved to:

```text
/home/mike/.codex/packages/standalone/releases/0.177.1-x86_64-unknown-linux-musl/bin/codex
  sandbox -P readonly
  --cd /tmp/n3-codex-b1-m8eo_pu8/candidate
  -- /usr/bin/python3 -B -c "print('B1_STARTED')"
```

Its complete error was:

```text
error building bubblewrap command: app-server socket directory must be a user-owned directory with mode 0700
```

Temporary diagnostic records are under `/tmp/n3-codex-b1-m8eo_pu8` and configuration experiments under `/tmp/n3-b1-ajp7_dvj`. They are disposable local evidence, not required inputs to reproduce the investigation. The sensitivity-control fixture was `/tmp/n3-b1-checker-control-bgxc4q8j`. No temporary files contain real credentials. Syntax checking parsed the diagnostic with Python's AST without generating repository bytecode. The maintained application suite was not rerun because application code and controls were unchanged.

## 3. Minimum candidate profile and effective-configuration limits

Use a custom restricted profile with **no root read grant, no profile inheritance and no blanket temporary-directory grant**. The named profile should expose candidate source read-only and a separate scratch directory writable. Add exact existing candidate files for a write role. Omit those file grants for read-only roles. There is no live-target path in the profile.

The current owner diagnostic generates this shape using real fixture paths. Section 9 explains why it replaces the previous explicit system-root enumeration:

```toml
[permissions.readonly.filesystem]
":minimal" = "read"
"/etc" = "deny"
"/nix/store" = "deny"
"/run/current-system/sw" = "deny"
"<resolved-installed-codex-executable>" = "read"
"/tmp/<fresh-fixture>/home/tmp/arg0-linux" = "read"
"/tmp/<fresh-fixture>/candidate" = "read"
"/tmp/<fresh-fixture>/scratch" = "write"

[permissions.readonly.network]
enabled = false

# The separate "exact" profile repeats those grants, then adds literal paths:
# "/tmp/<fresh-fixture>/candidate/source.py" = "write"
```

The installed executable is resolved to its existing canonical file, and the diagnostic creates the dedicated helper area before writing configuration. Those two exact runtime grants were added in section 8. Section 9 retains them while using native platform runtime paths and explicit denials. No individual loader-cache grant or exception below `/etc` is emitted. The filesystem roots remain restricted; `:minimal` is not a full-disk read or write grant.

For `sandbox`, `-P readonly` selects the named permission profile. For later `exec`, the proposed selection remains `default_permissions="factory-trial"` plus its generated profile table. Do not combine it with older `sandbox_mode`, `sandbox_workspace_write` or `--sandbox`, which can select the older system. [Official profile configuration](https://learn.chatgpt.com/docs/permissions).

The source for the CLI diagnostic resolves configuration and passes the resulting permission profile to `SandboxManager`. Explicit `-P` normally omits managed requirements unless `--include-managed-config` is requested. Thus a standalone fixture probe does not establish the eventual authenticated exec loader, managed requirements or tool availability. `--strict-config` is unsupported for `codex sandbox`; it cannot be used to claim stronger verification here. [Versioned diagnostic implementation](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/cli/src/debug_sandbox.rs).

**Effective enforcement has not been established in this runner.** The positive/negative configuration experiments establish meaningful selection/type validation, but not successful kernel enforcement. The proposed profile must pass the owner diagnostic before it can become an accepted execution configuration.

### Original B1 concern about `:minimal`

In 0.177.1, the native Linux `:minimal` runtime expansion includes `/etc` alongside system binary/library paths. The same implementation starts restricted-read views from an empty filesystem, adds permitted roots, binds writable paths, masks privileged daemon directories and filters out writable roots that do not yet exist. These source facts explain both the current failure and important file-operation limitations. They are source evidence, not locally executed inner-boundary tests. [Versioned Linux boundary implementation](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/linux-sandbox/src/bwrap.rs).

The governing requirement excludes sensitive host files. A broad `/etc` read grant therefore needs justification or removal. The original explicit-root correction attempted to remove that grant, but the owner-observed alias failure shows it is not a reusable runtime solution on this version. Section 9 instead evaluates the native runtime with `/etc` denied in full, without another sandbox layer.

## 4. Owner-executable diagnostics

From the application's root in an ordinary local terminal:

```bash
cd /home/mike/Desktop/apps/dev/N3-Software-Factory/engineering-harness
python3 docs/diagnostics/codex_b1_probe.py
```

The script creates a fresh `/tmp/n3-codex-b1-*` fixture and retains its exact config, argv, sanitized child outputs and `results.json`. It has no provider callback, agent invocation or registration code. It reads shared-directory metadata but never changes shared-directory permissions. A 15-second deadline bounds each child; timeout/interruption terminates its process group. Only the script's disposable candidate files may be modified. No package, Git or remote endpoint is used.

Both the `/bin/sh` smoke and Python smoke must succeed before the script starts its substantive permission probes. It then tests two named profiles and records:

- Allowed candidate reads, denied reads of synthetic unrelated/credential/activity/mock-target files, and a symlink escape attempt.
- Denied protected-file edits; read-only source denial versus exact-file in-place write permission; allowed scratch writes; denied unapproved new siblings.
- Default cache creation beside read-only source versus bytecode generation explicitly redirected to scratch.
- Observed support for an approved-but-missing file, deletion of an approved existing file and replacement from scratch. These are labelled observations because B1 must discover their capability, not presume it.
- Connection denial to a short-lived synthetic host-loopback listener, after a trusted positive connection establishes that the listener is reachable. If that positive control cannot start, network evidence is incomplete. No external address is contacted.
- Host-side preservation of the synthetic protected files after the probes.
- Denied listing of each configured denied runtime directory that exists on the host. This discards directory entries and never reads a real credential file. The generated grant/denial lists and host runtime-alias metadata are retained for review.

Interpret exit codes carefully: **0** means the tested command checks passed, **1** means a check failed, and **2** means startup or another prerequisite prevented completion. A blocked namespace is never counted as a denied-read pass. Capability observations are recorded separately from mandatory checks. Even exit 0 does not establish all network protocols, built-in filesystem tools, auth separation, process-memory isolation or the authenticated exec configuration.

For a smaller metadata-only comparison, run this inside the ordinary terminal and compare with section 1:

```bash
python3 -c 'import os,stat; from pathlib import Path; p=Path("/tmp").resolve()/f"codex-daemon-{os.geteuid()}"; print(p); s=p.lstat(); print("uid",s.st_uid,"mode",oct(stat.S_IMODE(s.st_mode)))'
```

If the directory is absent, that command reports absence; the main diagnostic lets Codex prepare it normally. If it is mode `000` in the ordinary terminal too, or startup fails for another reason, retain that output and stop. No manual chmod/chown, unmount, security-policy change or unrestricted Codex mode is part of this procedure.

## 5. Tool routes and required enforcement

Source inspection at `rust-v0.177.1` provides substantially stronger architectural evidence than CLI help alone, while remaining distinct from installed-binary execution evidence:

| Route | Versioned source evidence | B1 conclusion |
| --- | --- | --- |
| Shell / `exec_command` and continuing processes | Unified execution constructs permission-aware requests and delegates startup through the execution/sandbox path. [Unified exec runtime](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/core/src/tools/runtimes/unified_exec.rs). | Native profile is the intended boundary. Verify descendants and resumed commands retain it; no runtime pass here. |
| Patch tool | Patch runtime supplies an explicit filesystem sandbox context. Approval policy `Never` does not request unsandboxed approval. [Patch runtime](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/core/src/tools/runtimes/apply_patch.rs). | Patch writes cannot be inferred safe from shell tests. Do not assume its ability to request extra permissions grants them. |
| Image read | `view_image` passes a sandbox context for metadata and file bytes. [Image handler](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/core/src/tools/handlers/view_image.rs). | No source evidence here of an unconditional privileged image read. Disable it for the initial text-only trial unless verified. |
| Local filesystem reads/writes | Local filesystem routes restricted operations to `SandboxedFileSystem` when a restrictive context is supplied. [Local filesystem dispatch](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/exec-server/src/local_file_system.rs). | Callers supplying the correct context remain essential. Broad/default read policies can select direct reads. |
| File-helper enforcement | Filesystem helpers use `SandboxManager` with the supplied permissions and an allowlisted helper environment. [Filesystem sandbox runner](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/exec-server/src/fs_sandbox.rs). | Supports reuse of native machinery. Caller/context coverage still needs independent verification. |
| Hosted search, MCP, apps, browser/computer tools, plugins and nested agents | These capabilities have controls distinct from sandboxed command networking. Codex service traffic is also separate. [Official scope of network controls](https://learn.chatgpt.com/docs/permissions#scope-and-enforcement). | Disable unused routes. `network.enabled=false` alone cannot close them. No authenticated tool-inventory evidence was obtained. |

The standalone script exercises the native **command** path only. It does not call internal RPCs, launch an app-server, send a fabricated model turn or test internal file helpers directly. Matching source is supporting design evidence, not proof that the installed build covers every model-facing route. The initial text-only trial can reduce the surface by disabling image and other unnecessary capabilities, but the effective tool set must still be verified before an authenticated call.

Native model/authentication networking can remain available while sandboxed command networking is disabled by the separate mechanisms. B1 did not exercise real credentials, provider service traffic or every network escape route. Credential files, provider `/proc`/fd access, inherited sockets and independent process cleanup remain acceptance checks. No shell command name denylist can replace these controls.

## 6. Exact-file candidate development limitations

An isolated candidate remains mandatory. Never give an agent write access to `/home/mike/Desktop/apps/dev/factory-test` or mount the live target into its tool boundary. B1 used only generated synthetic files and did not inspect that registered repository.

Versioned upstream tests explicitly construct a writable existing-file bind, including a file under a denied parent. This supports exact-file grants as an intended native feature; those tests were read, not rerun or attributed to this installation. [Exact-file mount construction test](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/linux-sandbox/src/bwrap_tests.rs#L1103).

| Operation | Expected limitation / evidence needed | Factory implication |
| --- | --- | --- |
| Modify existing approved file in place | Intended native exact-file capability; local runtime unverified. | A small existing-file correction can be a viable first write trial after verification. |
| Create a new approved file | Native Linux construction omits missing writable roots. A literal grant to an absent path must not be assumed to provide creation authority. The owner probe records the result. | Existing-file-only operation is insufficient for general feature development. A later reviewed design may precreate explicitly authorised candidate placeholders while preserving the original “absent” baseline; this is not implemented here. |
| Create unapproved siblings | Candidate parent stays read-only. Must be denied even for a write role. | Do not grant the parent directory simply to make a creation error disappear. |
| Delete an approved existing file | Exact file bind mounts commonly reject unlink of the mount point. Actual result remains unverified. | Deletion may need a separately validated controller representation or separately approved scope design. A source-wide write grant is not an implicit remedy. |
| Atomic replacement | Creating a temporary sibling requires directory write authority; moving from scratch can fail across mounts or at the target mount point. Owner probe observes these cases. | Some editors/formatters use atomic replacement and may fail even when ordinary content writes work. |
| Native patch update | Upstream patch updates use filesystem writes for existing content; its regular-file replacement operation opens with create/truncate semantics. [Patch implementation](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/apply-patch/src/lib.rs) and [regular-file operations](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/exec-server/src/regular_file.rs). | Existing-file updates are plausible without requiring a rename, but real patch-route enforcement remains unverified. |
| Tests and generated caches | Read-only modules can be read while default `__pycache__`, `.pytest_cache`, build products or coverage files beside source are denied. | Redirect outputs to scratch, e.g. explicit bytecode output, pytest `-p no:cacheprovider --basetemp <scratch>`, and project-native build-output options. Use already provisioned dependencies. Do not run live/infrastructure tests. |

The source-derived predictions in this table are not reported as observed denial results. The owner diagnostic measures them without silently widening permissions.

Preserve the distinction between execution-time scope and promotion-time scope. A wholly writable disposable copy plus a post-run diff can protect the live target, but does not enforce the governing plan's exact-file authority during execution. Adopting that design would be a material owner-reviewed requirement/design change. Additional outer Bubblewrap alone would not resolve CRUD limitations caused by exact-file mounts.

## 7. Minimum boundary and acceptance status

The smallest credible boundary is a trusted Codex provider using native, custom restricted permissions for its tools, a separate per-run candidate, explicit runtime reads, scratch-only ancillary writes, disabled command networking, disabled external capabilities and no escalation. Existing controller approval, candidate validation and controlled application remain necessary. None of these requires a custom command broker, proxy, additional service or alternate provider.

| Required property | B1 status |
| --- | --- |
| Identify rejected directory and runner-specific mask | **Verified locally**, supported by exact-version source. |
| Named profile and type validation | **Observed configuration evidence**. |
| Candidate-only reads and denial of unrelated synthetic reads | **Unverified inner enforcement**; diagnostic supplied. |
| Read-only source protection and writable scratch | **Unverified inner enforcement**; diagnostic supplied. |
| Command networking disabled | **Unverified inner enforcement**; positive-control diagnostic supplied. |
| Existing exact-file writes | **Supported by source/configuration evidence**, runtime unverified. |
| New-file/deletion/atomic replacement semantics | **Source/OS-based limitations identified**, observations pending. |
| Patch, image and filesystem-helper coverage | **Versioned source evidence**, no runtime tool-route pass. |
| Credential/provider-process separation and full external-tool suppression | **Outstanding acceptance evidence**; no real credential test attempted. |
| Need for an additional outer Bubblewrap layer | **Not demonstrated**. Do not add one merely because nested Codex fails here. |

An outer layer becomes justified only by a specific native gap that survives the supported host diagnostics and configuration review, such as an unavoidable model-visible privileged file route or inherited configuration that cannot be suppressed. First prefer disabling an unnecessary route or narrowing native grants. If a necessary route cannot be contained, keep execution disabled and bring the smallest explicit alternative back for owner review. Wrapping the authenticated provider is not by itself a solution to tool access to credentials or networking, and may introduce another nesting/startup problem.

The next decision is therefore **revise the two identified profile/runtime assumptions and obtain ordinary-terminal native enforcement results before proceeding to complete integration**. A successful owner command-probe result would resolve important B1 uncertainties, but would not pass the full governing Gate 2 or authorise an authenticated agent. The factory's real provider remains disabled throughout.

## 8. Owner follow-up — runtime-helper visibility correction

### Owner-observed result

The owner ran the diagnostic from an ordinary local terminal and reported that the earlier socket-directory permission error no longer occurred. The new startup error was:

```text
bwrap: execvp /tmp/n3-codex-b1-5aws9hqp/home/tmp/arg0-linux/codex-arg0uwho0V/codex-linux-sandbox: No such file or directory
```

This is owner-observed startup evidence. It confirms progress beyond the previous failing check, but no successful Python smoke sentinel, source access or permission enforcement result was supplied. It must not be recorded as a passed boundary test.

### Investigation

The original diagnostic allowed system binaries/libraries, candidate reads and scratch writes, but omitted the installed Codex executable and its private helper directory. That omission can hide a runtime executable from the filesystem view even though it exists on the host. [Upstream issue 29049](https://github.com/openai/codex/issues/29049) describes this failure pattern and explains why helper paths discovered in another process are unstable. Its broad release-directory workaround is unnecessary for this diagnostic.

The `rust-v0.177.1` alias implementation creates helper directories under `$CODEX_HOME/tmp/arg0-linux/codex-arg0…` on Linux. The random directory is retained for that invocation's lifetime. Its `codex-linux-sandbox` alias is a symlink to the current executable. Consequently the sandbox needs both the alias location and the executable target visible. A helper path captured from a separate `doctor` or prior diagnostic process cannot identify the next invocation's random directory. [Versioned alias creation and lifetime](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/arg0/src/lib.rs#L318).

The owner error is consistent with those missing grants. The corrected owner rerun is still needed to verify that this resolves the failure. An `execvp` “No such file” message can also arise from a missing executable loader; existing system-library and loader-cache grants are retained, and no new host-wide read grant was added to guess around that possibility.

### Diagnostic correction

The existing diagnostic now:

1. Resolves the selected Codex command through its symlink chain to the existing executable file and invokes that canonical path. Both profiles grant that **exact file** read access. No executable parent, release collection or personal Codex directory is granted.
2. Canonicalizes the fresh fixture root and creates only its dedicated `home/tmp/arg0-linux` helper area before generating the profile. Both profiles grant that area **read-only**. This stable, isolated area covers each invocation's subsequently generated random child directory without wildcard discovery, polling, stale paths or access to the rest of the diagnostic home.
3. Covers generated helper symlink targets through the separate exact executable grant. It records the actual `runtime_read_grants` in `results.json` so the owner can inspect the effective generated path list.
4. Adds positive checks for executable reads, reads through a synthetic runtime symlink and a synthetic helper-area sentinel. A denied-write probe targets only that disposable sentinel; the installed executable is never a write-test payload. Added synthetic private files in the diagnostic home and helper parent must remain unreadable and unchanged.

All original credential, unrelated-repository/activity/mock-target, symlink escape, read-only/scoped source, cache, scratch and network checks remain. Candidate authority and `network.enabled=false` are unchanged. Only the trusted CLI creates its runtime aliases; model-generated commands receive no helper-area write grant. The helper area contains no authentication data. The diagnostic does not read or grant the personal authentication home, entire user home, whole `/tmp`, fresh diagnostic home or its general `tmp` parent.

### Correction verification and remaining acceptance

- Executing the updated driver here produced fixture `/tmp/n3-codex-b1-x_6khkf4`, diagnostic exit **2**, child exit **1**, empty stdout and the previously established shared-directory `0700` error. This restricted runner still cannot validate the owner's new execution path. No privilege or mount workaround was attempted.
- Inspection with standard-library `tomllib` confirmed exact executable and helper-area **read** rules in both profiles; candidate **read**, scratch **write** and networking **false** were retained. No broad root/home/tmp grants were present. The synthetic runtime link resolved to the exact selected binary.
- Python AST parsing validated driver and embedded checker syntax. Inspection confirmed all original check names remained. No complete provider or application source was changed, and the real provider's unconditional disablement remains.

The owner should rerun the same section 4 command from the normal terminal. The next fresh fixture will contain the corrected configuration and runtime grant list. A successful smoke must precede interpretation of individual permission checks. Until those results arrive, runtime startup and native enforcement remain unaccepted; no authenticated invocation is authorised.

## 9. Second owner follow-up — merged-`/usr` aliases and native runtime evaluation

### Observed failure and host layout

The owner reports that the section 8 correction now launches the Codex sandbox helper, followed by:

```text
Failed to execvp /usr/bin/python3: No such file or directory (os error 2)
```

The owner verified `/usr/bin/python3 -> python3.10`, `/bin -> usr/bin`, `/lib -> usr/lib`, and `/lib64 -> usr/lib64`. Python names `/lib64/ld-linux-x86-64.so.2` as its ELF interpreter and uses libraries under `/lib/x86_64-linux-gnu/`. Read-only metadata inspection here independently found the same symlink targets, including the Python target. No host link was changed.

A present executable can yield ENOENT when the kernel cannot open its ELF interpreter. Mounting `/usr` and `/usr/lib64` does not itself make the absolute `/lib64/...` interpreter path exist inside an otherwise empty filesystem view. The successful helper launch therefore does not establish that the generic dynamic-loader runtime is complete.

### Versioned implementation and upstream limitation

[Issue 34530](https://github.com/openai/codex/issues/34530) reports the same distinction between manually enumerated system paths and the native runtime profile. It was filed against an earlier version; its relevance to 0.177.1 is established by the versioned implementation, not inferred solely from the issue remaining open.

The pertinent 0.177.1 path is:

1. `resolve_for_enforcement()` obtains readable roots through `FileSystemSandboxPolicy::readable_roots()`. That function requests effective-path normalization while deduplicating explicit roots. `normalize_effective_absolute_path()` invokes the path canonicalization helper. [Permission-root calculation](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/protocol/src/permissions.rs#L1419) and [enforcement projection](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/protocol/src/permissions/enforcement.rs).
2. The helper preserves nested symlinks, but permits canonicalization of top-level aliases. Thus preservation work for nested source/runtime paths does not preserve an explicit `/lib64` or `/bin` root as that top-level alias. Adding both its logical and canonical names to the explicit rules does not remedy this normalization. [Versioned canonicalization helper](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/utils/absolute-path/src/lib.rs#L173).
3. Linux mount construction adds `:minimal`'s platform paths **after** resolving explicit roots. Those literal platform paths reach the read-only mount loop, retaining the loader/shell aliases. Explicit deny roots are subsequently masked. This identifies a distinct supported native path, rather than another guessed Python/library grant. [Versioned runtime mounts and denials](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/linux-sandbox/src/bwrap.rs#L511).

**Conclusion:** the explicit top-level read-alias limitation remains in 0.177.1. No supported per-rule “do not canonicalize” switch was established. Resolving Python to its real executable or invoking its ELF loader manually would leave the generic shell/tool problem unresolved. No such workaround was implemented.

### Proportionate supported evaluation

The diagnostic now uses native `:minimal` read access, preserving the existing exact Codex executable and fresh helper-area grants. It explicitly denies **all of `/etc`**, rather than trying to enumerate its secrets. It also denies `/nix/store` and `/run/current-system/sw`, removing additional native runtime roots beyond the conventional `/usr`-based baseline. No `/etc/ld.so.cache` exception remains. These are native `deny` subtree rules; no new mounts, broker, copied runtime, host symlink changes or alternative provider is introduced. [Supported permission rules](https://learn.chatgpt.com/docs/permissions#filesystem-permissions).

This is a reusable baseline for conventional Linux tool runtimes, subject to observed compatibility. Denying all of `/etc` can affect software needing NSS/configuration or a nonstandard loader cache. Excluding Nix/system-profile paths deliberately leaves Nix-dependent tools unsupported in this baseline. A relevant failure must be reported for a specific reviewed requirement; it must not trigger broader grants or a secret-file blacklist automatically.

The intended security comparison with the previous explicit-root profile is:

| Access | Current evaluation |
| --- | --- |
| System binaries/libraries and top-level aliases | Native runtime read-only; covers shell and ELF-loader paths. The original `/usr` baseline already included the usual `/usr/sbin` target of native `/sbin`. |
| `/etc`, including loader cache and sensitive configuration | Entire subtree denied; stricter than the previous single loader-cache read grant. |
| Extra native Nix/system-profile roots | Explicitly denied. |
| Personal homes, private activities, unrelated repositories and whole `/tmp` | No new grants. Existing synthetic denial checks retained. |
| Codex executable/helper area | Existing exact executable and fresh helper-subtree read grants only; write tests remain confined to a disposable sentinel. |
| Source, scratch, scoped writes and networking | Existing rules and every existing probe retained. Networking remains disabled. |

This comparison is **configuration/source evidence, not demonstrated runtime equivalence**. Equivalence is an acceptance condition for the owner rerun: both smokes, every mandatory existing restriction check and each applicable denied-runtime-directory check must pass. Any newly readable protected resource is a failure, even if executable startup succeeds.

### Diagnostic changes and actual verification

- Added a `/bin/sh` smoke before the unchanged Python invocation. This checks a generic shell/loader path without resolving executable aliases, modifying links or executing operational commands. Only its built-in `printf` runs. Both smoke outputs must match before the substantive probes start.
- Added denied-directory listing probes for the denied runtime roots present on the host. They discard returned entries and do not open credential files. Existing synthetic credential, repository, activity, source, cache, runtime-helper and network checks remain. Enforcement results are selected separately from startup records so the second smoke cannot alter success accounting.
- Added `runtime_strategy`, `runtime_denials` and `runtime_aliases` to disposable `results.json`, alongside the existing grant list. Both named profiles use the same runtime policy.
- Running the updated diagnostic here created `/tmp/n3-codex-b1-uebkt8vw`. It exited **2**, with the shell smoke subprocess exiting **1** at the established masked daemon-directory check. No inner runtime/enforcement check ran. No escalation or security workaround was attempted.
- Standard-library TOML inspection verified native runtime selection, all three subtree denials, retained executable/helper/source/scratch rules, disabled networking and absence of root/home/tmp grants or a loader-cache exception in both profiles. Driver/checker AST parsing passed, and all prior check names remained. The shell smoke command's syntax and expected output were separately verified through an ordinary subprocess here; that is not native-profile enforcement evidence.

Rerun the same section 4 command from the normal terminal. The user-facing command and fixture isolation are unchanged. If the native configuration still cannot preserve runtime availability **and** enforce the denials, record the exact failed check and stop this version's integration path. Do not continue adding speculative runtime permissions. The explicit-alias issue remains an upstream limitation; the native-profile alternative remains an evaluation until the required results demonstrate its boundary. Real provider execution stays disabled.
