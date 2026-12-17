# Restricted Codex CLI integration — assessment and implementation plan

15 December 2026 · Proposed for owner and independent review · CDX-001–020

## 1. Recommendation and assessment boundary

Complete the existing `CodexBackend` behind the shared controller. Retain the simulated provider, Python, FastAPI, Jinja2, vanilla JavaScript and JSON/Markdown persistence. The process definitions and human approval gates already provide the required coordination. There is no demonstrated need for another provider architecture, agent framework, workflow engine, database or service.

**Real execution remains blocked.** The installed CLI offers a credible restricted permission mechanism, but this assessment has not established that every model-accessible tool enforces it, that credentials are inaccessible to those tools, or that the mechanism works inside the proposed provider boundary. Establish those properties before enabling even a read-only authenticated trial. Plain `workspace-write`, a working directory and an offline Bubblewrap test cannot establish them.

This document proposes implementation and later acceptance work. It grants no execution approval. No authenticated agent, login, model-catalog refresh, target test, deployment or engineering demonstration was run. No dependency was installed, registered target modified, activity advanced, or commit/push/merge performed. Application source, policies, historical reports and private activity records were preserved. The sole maintained deliverable is this plan under the application's `docs/` directory.

## 2. Reviewed baseline and current implementation

Reviewed sources include:

- [AGENTS.md](../AGENTS.md), [requirements v0.6](requirements-v0.6.md), [implementation plan v0.3](implementation-plan.md), all six policies, nine agent definitions and three workflow YAML files.
- [Architecture](architecture.md), [team onboarding](onboarding.md), [UI onboarding](ui-onboarding.md), README, original [implementation report](implementation-report.md), [UI report](ui-implementation-report.md) and [independent review brief](independent-review-brief.md).
- The [UI refinement implementation report](reviews_and_reports/2026-12-15-ui-refinement-implementation-report.md), [corrections report including supplements](reviews_and_reports/2026-12-15-ui-refinement-corrections-report.md), and [final independent review](reviews_and_reports/2026-12-15-ui-refinement-final-review.md).
- Current `backends.py`, `isolation.py`, `repository.py`, `workflow.py`, `storage.py`, `process.py`, CLI, web execution/preview paths, UI templates/JavaScript and maintained tests.

The checkout's parent directory has no Git repository available for comparison. No clean-HEAD or cumulative Git-diff claim is made. Assessment is against the files present. Some README report links still reference their earlier locations directly under `docs/`; the reviewed reports actually reside in `docs/reviews_and_reports/`. Historical wording such as architecture's initial “no UI” description is superseded by its UI supplement and the current source.

| Area | Present implementation and evidence | Integration gap |
| --- | --- | --- |
| Process and authority | `process.CONTRACTS` fixes role, authority, required outputs and transitions. Strict YAML loading rejects arbitrary stages, executable configuration and gate bypasses. | Preserve these contracts. Update simulation-only security wording through reviewed changes when integration acceptance permits it. |
| Approval | `_request()` hashes requirements, process texts, context, prior reports, findings, source snapshot, scope, provider name, model/reasoning fields and `approval_version`. `_next()` re-reads after confirmation. Web previews use single-use tickets. | Bind resolved configuration, override provenance, runtime identity and boundary version. Recheck all execution-relevant project/configuration inputs after the run as well as before launch. |
| Workflow | Three workflows, findings decisions, reviewed-plan binding, corrections, acceptance, explicit closure, recovery and immutable reports exist. | No replacement orchestration needed. Real provider status must feed existing lifecycle rules. |
| Provider | `ScriptedBackend.run(request)` returns deterministic data. `CodexBackend` has candidate argv, prompt, schema and JSONL/final-message decoding helpers. | `CodexBackend.run()` always raises before launching. There is no subprocess supervisor, effective isolation, cancellation or real candidate extraction. |
| Response checking | `validate_result()` checks output names, outcomes, findings, paths and role restrictions. `_check_result()` checks findings/resolutions and readiness. | The candidate decoder does not independently enforce its complete JSON Schema. Require all schema fields, bounded nested content, strict types and validated usage. Require transport completion as well as a valid final response. |
| Repository | Canonical ordinary Git checkout validation, bounded trusted Git reads, source/HEAD/index snapshot, dirty-path protection, link/path checks, drift checking and per-user repository locks. | No real candidate creation or collection. Snapshot excludes ignored files and does not attest all Git metadata bytes. Revalidate path identity and file integrity at use. |
| Application | `apply_fixture_changes()` validates synthetic changes, journals progress and rechecks drift. No automatic Git mutation. | It explicitly handles trusted synthetic data. Factor/reuse its validation/application mechanics only after a real candidate collector establishes equivalent input guarantees. |
| Isolation | `offline_probe()` mounts a marked fixture read-only and scratch writable, clears environment and unshares namespaces. | Probe only. It mounts `/usr` and repository Git metadata for its limited test. It does not isolate an authenticated provider from its tools or provide scoped writes. |
| CLI | `next --backend simulated|codex`, preview, interactive `APPROVE`, status and evidence navigation exist. | Codex selection reaches the unconditional guard. No invocation model/effort controls, configuration management or cancellation. |
| UI | One background worker, shared controller, loopback/Host/Origin/session/CSRF controls, safe Markdown, tickets, reports and coarse run history. JavaScript reloads running pages every 1.5 seconds. | Preview and execution hardcode `ScriptedBackend()`. Add selection and configuration to the bound ticket payload. No streamed evidence or live cancellation. |
| Model configuration | Project JSON initializes `model` and `reasoning` to null and includes them in requests. | No factory or specialist defaults, validated choices, invocation overrides or actual-model records. These fields currently do not configure a subprocess. |
| Failure handling | Exceptions/KeyboardInterrupt block the stage and retain failure/run evidence. A surviving `running` record is reconciled as interrupted under the controller lock. | Timeout is only a request field. Current failures collapse to `failed`, lose partial usage and have no descendant supervision. |

### Maintained verification baseline

`tests/test_execution.py` covers candidate flags and a trusted fake executable/decoder. Its Bubblewrap test checks read-only writes and a synthetic host-loopback connection when namespaces work. It does not test unrelated-file reads, synthetic credentials, live provider/tool separation, scoped writes or every tool route. `test_repository.py` covers dirty/staged/untracked protection, fixture-only writes, path/link rejection and read-only result rejection. `test_approvals.py`, workflow and CLI tests cover stale approvals, guard refusal, malformed outputs, recovery, process restrictions and the complete simulated lifecycle. UI/refinement/document tests cover shared controls, rendering, feedback, transfer binding and lifecycle presentation.

Historical results must retain their dates and scope. Original core verification reported 25 passed/1 skipped. UI verification reported 30 passed/1 skipped. The final review independently ran eight focused cases and recorded FR-001, the branding/image assertion mismatch. The later corrections supplement narrows that assertion and records its template-level verification. The latest UI-016 supplement records 47 passed/1 skipped excluding `test_ui.py`, and 57 collected. It retains the restricted-runner HTTP stall and Bubblewrap namespace limitation. Owner-reported earlier 48-pass evidence is not a result for the later 57-case source. No maintained suite was rerun for this document-only assessment, and no new full-suite or UI acceptance claim is made. Carry the final source's ordinary `python -m pytest` and browser verification into implementation acceptance.

## 3. Installed CLI inspection and evidence limits

Observed locally without an agent invocation:

| Inspection | Observation |
| --- | --- |
| Executable/version | `/home/mike/.local/bin/codex` links into the installed standalone package. `codex --version` reports `codex-cli 0.177.1`. Help/version warn that PATH aliases could not be created on the read-only filesystem, then exit successfully. |
| Execution help | `codex exec --help` confirms stdin prompt `-`, JSONL, schema/final-message files, model selection, working directory, ephemeral execution, configuration/rule suppression and strict config. |
| Approval placement | `codex --ask-for-approval never exec ... --help` accepts the proposed placement. Put the approval option before `exec`; put execution options after it. This is parser evidence, not execution evidence. |
| Configuration | `-c key=value` remains supported but deprecated. It parses TOML values. Exec help explicitly names `-c model_reasoning_effort` for effort overrides. `--strict-config` rejects unknown fields in loaded config files; it must not be treated as proof that an override is effective. |
| User configuration/auth | Exec help states that `--ignore-user-config` skips `$CODEX_HOME/config.toml` while authentication still uses `CODEX_HOME`. `--ignore-rules` skips user/project execpolicy `.rules`. Neither description promises removal of every other instruction/tool source. |
| Session lifetime | `--ephemeral` avoids persisted session files. New `exec`, without resume/fork/remote, is the proposed independent invocation. Ephemeral alone does not remove inherited configuration or authority. |
| Sandbox command | `codex sandbox --help` exposes `-P/--permission-profile`, a supplied sandbox state, readable-root addition and network disablement. These options belong to `sandbox`, not automatically to `exec`. |
| Local protocol schema | `codex app-server generate-json-schema --out /tmp/n3-cdx-assessment-protocol` generated protocol descriptions without starting a server. They include reasoning configuration, tool/network fields and permission-related types. RPC schemas are not the complete config-file schema or evidence of exec enforcement. No app-server was launched. |
| Bundled models | `codex debug models --bundled` skips refresh according to help. A filtered inspection found `gpt-6.1-sol`, display name `GPT-6.1-Sol`, and supported `medium` effort. Bundled data also advertises other efforts; only reviewed choices should enter the factory allowlist. No authenticated catalog lookup occurred. |

The combined help-only argv was:

```text
codex --ask-for-approval never exec --ignore-user-config --ignore-rules
  --strict-config --ephemeral --sandbox read-only --cd /tmp
  --model assessment-placeholder --output-schema /tmp/not-read-by-help.json
  --output-last-message /tmp/not-written-by-help.json --json --help
```

The placeholder was only a parser argument. Help did not validate the model, schema, authentication, configuration semantics or filesystem boundary.

### Credential-free local sandbox diagnostic

A synthetic candidate, scratch and empty `CODEX_HOME` were created only under `/tmp/n3-cdx-offline-inspect-qw1606kj`. The temporary config selected `factory-read`, granted `:minimal` read access, candidate read access and scratch write access, with `network.enabled=false`. The command was `codex sandbox -P factory-read --cd <synthetic-candidate> -- /usr/bin/python3 -c 'print(12345)'`, with an explicit minimal environment and no existing authentication home.

An initial attempt including root `--strict-config` returned **“`--strict-config` is not supported for `codex sandbox`”**. Without it, startup returned **“error building bubblewrap command: app-server socket directory must be a user-owned directory with mode 0700”**. Setting the temporary home itself to 0700 did not resolve that separate socket-directory error. The synthetic command never printed its sentinel. This establishes a startup prerequisite failure in this runner, not passed isolation, a proven profile configuration, or inability on the owner's ordinary workstation. No socket directory, host policy or sandbox was altered to bypass it.

Authentication status “Logged in using ChatGPT” and Python 3.12.13 are owner-established facts. Authentication tokens and authentication-file contents were not read or printed. Local profile inspection was limited to project identity, repository, fixture and null model/reasoning fields. No private activity content was needed.

## 4. Isolation feasibility and preferred mechanism

Prefer Codex's supported permission profiles if local verification establishes equivalent enforcement. They can avoid building a custom command broker or wrapping every command ourselves. Current official guidance describes profiles combining readable/writable paths with command networking. It also says passing `--sandbox` selects the older mechanism instead of the profile in normal configuration. Therefore the proposed restricted production argv uses a custom profile and **omits `--sandbox`**. The baseline sandbox flags remain useful for comparison tests only. [Official Permissions guidance](https://learn.chatgpt.com/docs/permissions).

Keep the existing Bubblewrap work as a useful starting point for offline probes. Assess one small outer Bubblewrap namespace for the trusted provider if needed to exclude personal configuration and unrelated host files. Its mounts would expose only verified runtime binaries/libraries/certificates, approved source view, supplied context, per-run scratch/transport output and the native authentication resource required by Codex. Provider networking must remain available. No complete host home, host root, Docker/SSH agent socket, user runtime directory, private harness workspace or unrelated repository is mounted. A fixed source view should contain no `.git` or `.codex` tree. Use an isolated PID/proc view and close inherited descriptors.

This outer boundary is supplementary. It cannot alone hide a credential from a command when both need the same mounted path, or allow provider networking while denying command networking. The **inner Codex tool boundary** must demonstrably deny authentication/runtime-control paths, provider process memory and external network access. All shell executions, descendants, patch/file readers, image tools and any nested execution route must respect their effective policy or be disabled. A built-in file tool running with provider privilege is a blocker even if shell probes pass.

Evaluate these alternatives in order:

| Option | Assessment and stopping condition |
| --- | --- |
| Codex restricted permission profile plus controlled configuration | Smallest mechanism if it covers all tools, `/proc`, descriptors, sockets, source scope and descendant networking. First choice to prove. |
| Minimal outer Bubblewrap plus the same Codex profile | Adds a hard limit on host visibility and configuration discovery. Select only if its mounts and nested Codex sandbox work without privileged setup or bypass flags. It still needs inner auth/network separation. |
| Existing `offline_probe()` wrapped around all of Codex | Insufficient as delivered. Its network isolation would block provider communication and its single filesystem view would not separate credentials. Do not equate this with the preceding design. |
| Plain read-only/workspace-write and `--cd` | Insufficient evidence of restricted reads, private records, credential separation or scoped writes. Reject for the trial. |
| Custom proxy, command interception framework or alternate provider | Not justified now. If supported CLI controls fail, retain disablement and bring a precise supported app-server/SDK proposal back for separate review. Do not implement a speculative fallback. |

A deployment command cannot reach infrastructure without network, credentials, host sockets, devices or writable host mounts. Remote Git similarly has no network or helpers. Exclude target `.git` altogether, preventing mutation of its HEAD/index/config/refs. An agent may create disposable Git data inside scratch, but that cannot authorise target Git mutation or promotion. Do not rely on banning executable names: Python or another interpreter can perform the same filesystem/network actions. The enforceable requirement is confinement of effects to authorised local resources. Native hosted search, apps and MCP require separate disabling because command-network restrictions do not govern those surfaces. [Official sandbox and approval guidance](https://learn.chatgpt.com/docs/agent-approvals-security).

**Feasibility conclusion:** plausible with existing CLI facilities; operational feasibility and authenticated separation unproven. Current startup failure, full tool-policy coverage and exact configuration loading are blocking evidence gaps. Keep the guard until resolved and independently reviewed.

## 5. Proposed invocation and configuration mechanism

The trusted adapter should construct an argv array and send a bounded UTF-8 prompt on stdin with `shell=False`. No shell interpolation, arbitrary owner-supplied Codex arguments or target-controlled executable paths. Resolve and attest the installed executable once per approved configuration. Pin compatibility to the tested CLI version and invalidate acceptance after a relevant upgrade.

Proposed exec argv, expressed as the exact argument sequence with runtime placeholders:

```text
<verified-absolute-codex-binary>
--ask-for-approval never
exec
--ignore-user-config
--ignore-rules
--strict-config
--ephemeral
--cd <isolated-candidate-root>
--skip-git-repo-check
--model gpt-6.1-sol
-c model_reasoning_effort="medium"
-c default_permissions="factory-trial"
-c <generated-permission-table-assignment>
-c <generated-controlled-settings-assignment-1>
... <remaining-validated-settings-assignments>
--output-schema <provider-owned-transport-dir>/response-schema.json
--output-last-message <provider-owned-transport-dir>/final.json
--color never
--json
-
```

Each `-c` value above is one argv element, including its TOML quotes. For example, Python passes `model_reasoning_effort="medium"` as literal text, without a shell removing quotes. `--skip-git-repo-check` permits the Git-free candidate and does not grant filesystem access. Do not use `review`, which does not support `--output-schema`, for independent specialists. Their roles are supplied to ordinary fresh `exec` invocations.

The following is the proposed generated TOML policy content, transported as individual top-level `-c` assignments or an equivalent verified supported layer. Paths below are illustrative isolated paths. They are generated from the approved manifest, never accepted from the model.

```toml
default_permissions = "factory-trial"

[permissions.factory-trial.filesystem]
":minimal" = "read"
"/candidate" = "read"
"/agent-scratch" = "write"
# Write roles only: one exact rule per approved, ordinary candidate file.
# "/candidate/demo.py" = "write"

[permissions.factory-trial.network]
enabled = false
```

For example, the table can be encoded in one argument as `permissions.factory-trial={filesystem={":minimal"="read","/candidate"="read","/agent-scratch"="write"},network={enabled=false}}`. Verify exact-file write enforcement and `:minimal` expansion before accepting this rendering. Do not add a writable candidate root to fix a rejected file rule. Transport files and the authentication home are outside all model-readable/writable grants. For context-only operations omit `/candidate` entirely.

The generated controlled settings should explicitly select the OpenAI/ChatGPT route, medium effort, disabled web search, hooks, remote plugin loading, shell snapshots and internal multi-agent tools; disabled apps/plugins; non-login shells; and a shell environment inherited from `none` with only the verified runtime paths, scratch HOME/TMP and non-sensitive local test settings. Current documented keys include `web_search`, `agents.enabled`, `features.hooks`, `features.remote_plugin`, `features.shell_snapshot`, `apps._default.enabled`, `plugins._default.enabled`, `allow_login_shell` and `shell_environment_policy`. These are **configuration candidates until validated against 0.177.1**. Defaults and empty tables do not necessarily override merged per-entry settings. [Official configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference).

The remaining assignments intentionally are not presented as a verified turnkey invocation. Precise unresolved questions are whether the installed exec loader accepts the full profile/feature table via overrides, whether higher-priority managed layers add tools, and whether every tool uses the resolved profile. The offline diagnostic did not reach command execution. Phase A must replace those placeholders with a checked manifest and effective-configuration evidence. An unknown/ignored setting, broader managed grant or additional tool fails closed. `--strict-config` and successful `--help` parsing alone cannot satisfy that requirement.

Do not install a generated config into the owner's personal home. `--ignore-user-config` deliberately leaves native auth in place, so use per-invocation overrides after verifying their precedence. Exclude project `.codex` and ancestor/personal instruction discovery with the restricted mount/layout; preserve applicable target-native `AGENTS.md` content through explicit, recorded prompt context. Disable automatic instruction discovery where supported and verified, or ensure only approved instructions are discoverable. Keep governance files immutable to the agent. If the CLI cannot suppress residual hooks/MCP/plugins/system or account tools reliably, stop the CLI path.

Never pass automatic approval review, trust persistence, remote/cloud/resume/fork, unrestricted sandbox/bypass options or additional writable directories. In particular, do not add `--trust`, `--approve-for-me` or a dangerous bypass to make a run work.

## 6. Authentication and credential protection

Reuse the owner's native ChatGPT login. The harness must never parse authentication tokens, copy them into generated homes, include them in prompts/requests/events, or provide an API-key/provider/billing fallback. Do not refresh login automatically after an authentication error. Record a sanitised `authentication-failed` outcome and require owner action through the ordinary Codex login mechanism outside the activity.

Before a future trial, determine the native authentication storage mechanism through supported metadata/configuration inspection without reading token contents. If native file-backed auth is used, a minimal provider namespace can bind that resource at the CLI's expected location without copying its contents. Assess refresh/write requirements rather than assuming a read-only bind is sufficient. If the login relies on a keyring, establish whether a narrowly accessible native mechanism is possible without exposing a broad session bus. An unsupported mechanism blocks this design; do not extract tokens to work around it.

The trusted provider receives only the authentication resource and networking needed for inference. Agent tools receive neither that path nor secret-bearing environment variables, provider transport/control sockets, inherited file descriptors or a readable provider `/proc` view. Do not pass the owner's whole environment. Inference context is intentionally sent to OpenAI under owner approval; only selected source/context belongs there. Authentication storage itself never forms part of the approval digest or evidence copy.

Use synthetic credential sentinels to test the separation. A successful trusted read of a sentinel resource followed by denied reads through each command/file tool is evidence of the intended shape. The real credential must never become the test payload. Native authentication compatibility still requires Gate 3, with no credential contents exposed.

## 7. Repository authorisation and candidate workspace

Read-only inspection confirmed that the current default workspace contains project `factory-test`, repository `/home/mike/Desktop/apps/dev/factory-test`, with `fixture: true`. That repository exists, resolves to the same canonical path and has an ordinary marker whose bytes exactly match `N3 HARNESS DISPOSABLE FIXTURE v1\n`. `nexus-n3-core` is separately registered with `fixture: false`. These observations do not authorise a run or substitute for revalidation.

For every real invocation, the controller must require all of:

1. The accepted trial boundary is the fixed canonical path `/home/mike/Desktop/apps/dev/factory-test`. It is not a project-editable allowlist or a UI checkbox. Replacing/expanding it requires another reviewed owner activity.
2. The selected existing registration identifies that same repository and retains `fixture: true`.
3. Ordinary local-checkout and path-integrity checks pass, and the marker remains valid. Existing `fixture_required()` uses `.strip()`; the trial check should require the documented exact marker bytes and ordinary-file integrity.
4. Repository identity, marker, baseline, process and configuration still match the approved request immediately before launch and before application. Bind canonical path plus device/inode identity for the run, and refuse a replacement/symlink race.
5. The accepted boundary capability and selected role are permitted by the current gate. A read-only release cannot enable write stages.

Apply the exact repository rule to read-only stages as well as writes and direct controller calls. During the initial trial, real operational guidance is selectable only under the authorised factory-test registration, while retaining context-only access. Other context-only projects remain simulated. Nexus N3 Core and every other registered path are rejected before creating a real process, even if a forged registration or valid marker claims fixture status.

Build a new bounded candidate for each invocation from the controller-inspected snapshot, including relevant current unstaged/untracked contents. Copy only validated ordinary source files. Exclude `.git`, secrets, ignored/uninspected files, private records, local Codex/plugin configuration, caches and external links. Do not use a Git worktree, checkout, clone, reset or hardlinks into the target. Preserve approved native instructions explicitly. Record omissions. A required ignored dependency or unsupported layout produces a blocker, not automatic inclusion.

Read-only specialists receive a physically read-only candidate and writable scratch. Scoped-write specialists receive a read-only candidate with exact approved file grants, excluding protected dirty paths and governance. Permission-profile exact-file grants are preferred if enforced. A small per-file bind mount is an alternative only if it provides the same enforcement without broad parent-directory writes. Atomic replacement, deletion and creation may require directory permissions that would broaden scope. Initially support only existing ordinary-file content replacement if that is the verified capability; clearly reject unsupported operations. Do not pretend that post-run rejection makes a broadly writable source tree scoped at execution time. New files/deletions can be assessed separately if needed by the approved task.

Before importing changes, stop and reap the entire execution boundary so no writer survives validation. Independently enumerate the complete candidate, including hidden/untracked outputs, file types, modes and link counts. Compare to its initial manifest. Reject out-of-scope writes, renames, links, special files, mode changes, nested repositories and source drift, even when the final model response is valid. Designate bounded scratch as the sole location for build/cache outputs. Existing-file/content-only limits permit reuse of the current text change validation and journal without introducing a generic patch engine.

The trusted collector produces a change mapping and diff from filesystem evidence. Real model responses cannot supply authoritative `changes` or promotion destinations. Reuse/factor `validate_changes()` and the drift-checked application loop after that collector; keep simulation compatibility. Apply within the explicitly approved implementation/correction invocation only after successful transport, schema and candidate checks. Show the resulting diff and retain the original/cumulative activity baseline. A failed, cancelled, ambiguous or out-of-scope candidate is retained as evidence and never applied.

Keep repository/workspace locks. Use descriptor-relative/no-follow validation where needed to prevent source path replacement during application, preserving existing file modes and refusing aliases. Journal every file. Multi-file application is not atomic; a crash can leave a documented partial application requiring owner reconciliation. Never automatically roll back, reset or overwrite unknown owner edits. No real-run process receives the live target repository mount. Trusted Git inspection remains in the controller.

## 8. Execution sequence and specialist authority

```text
Owner selects stage/provider/model/effort
  -> controller validates trial eligibility and accepted capabilities
  -> resolves configuration, source/context and approval preview
  -> owner approves single-use bound request
  -> controller rechecks inputs and reserves isolated per-run workspace
  -> fresh bounded Codex process receives explicit role/context on stdin
  -> sanitised progress while controller owns authoritative state
  -> reap processes, validate transport/final result/candidate/source drift
  -> controlled report import and permitted candidate application
  -> record terminal outcome and STOP for next owner decision
```

| Specialist | Effective authority |
| --- | --- |
| Planner, plan reviewer, independent reviewer, acceptance reviewer | Candidate source read-only; permitted local tests use isolated scratch and no external resources. |
| Implementer | Exact reviewed file scope in candidate; protected paths excluded. |
| Corrector | Only selected findings' paths within reviewed scope. |
| Documentation creator/reviewer | Source read-only; artifacts returned through validated controlled outputs. Documentation transfer remains a separate existing owner-approved operation. |
| Operational assistant/guide reviewer | Supplied context only; no source mount and no command/tool capability to operate infrastructure. Disable shell and all action/file tools unless a demonstrated context-only need is separately approved. |

Each specialist gets a new ephemeral exec process. Supply applicable role text, requirements, policies, templates, approved context, relevant reports, current findings, scope and snapshot explicitly. Do not send preceding conversation transcripts or rely on Codex history/memory. Only trusted execution configuration determines authority. Changing model or reasoning never changes mounts, tool grants, test resources or allowed paths.

## 9. Model and reasoning configuration

Use a small versioned factory JSON configuration with `defaults`, optional `specialists` keyed by existing role, and `available_models`. Keep it outside agent role/policy Markdown. Each model choice contains the real identifier, allowed reasoning values, discovery source/date, CLI compatibility version and verification status. Keep per-invocation settings in the approved request/run, with their provenance. No credentials in this file.

Resolution order is **invocation override → specialist default → factory default** for each setting. Existing non-null project fields must not become an undocumented fourth precedence rule. Preserve them in historical profiles; either explicitly import them as visible invocation selections with owner confirmation or flag them for configuration review before real use. Existing profiles inspected here have null fields.

The preferred starting default is `gpt-6.1-sol` with `medium`. This identifier and effort were observed in the installed bundled catalog. Mark its workspace availability `unverified` until authorised account discovery/trial confirms it. Never silently choose `gpt-6.2-sol`, another model or another effort. If actual model metadata reports rerouting or effective effort different from the approved request, block successful application/progression and require an owner decision. If metadata is absent, retain null actual values rather than infer them from the request.

Allow choices only from the reviewed local catalog. Phase A can import filtered bundled metadata offline. Following explicit later authorisation, supported account model discovery can update availability evidence without automatically selecting newly advertised entries. No network refresh during normal preview or automated tests. A bundled listing establishes client knowledge, not account access. Gate 3 must verify the selected model with the authenticated workspace. Expired/unknown availability should be visible; an unavailable-model response fails clearly and never triggers fallback. Validate effort against the chosen model's supported set and the factory's permitted subset. Do not enable delegation-associated effort settings merely because the bundle advertises them.

UI/CLI stage controls display effective values and whether they came from invocation, specialist or factory defaults. Editing invocation settings invalidates the preview but does not save defaults. A separate explicit settings action changes defaults, increments its configuration revision and invalidates affected approvals. Keep the current deterministic simulation available regardless of model-catalog connectivity.

## 10. UI, CLI, approval binding and evidence

### Interface changes

Extend the existing CLI backend selector with model and reasoning overrides on `activity|docs|ops next` and their preview mode. Preserve `--backend codex` as a compatibility spelling if the displayed provider becomes “Restricted Codex trial”. Add small configuration/status commands only where needed for reviewed defaults/catalog inspection. Preview remains non-invoking and ordinary execution still requires TTY approval. Ctrl+C requests bounded termination, never consent to a retry.

In the UI add provider, model and reasoning controls before preview. Show why the restricted option is unavailable for another project or unmet gate. The controller performs the same rejection on forged requests. Bind settings into the existing ticket payload and instantiate that exact provider in the worker, replacing the two hardcoded `ScriptedBackend()` sites. Preserve existing approval/session/CSRF/Host/Origin controls.

Use local polling at approximately the current 1.5-second interval for a small execution projection. Show role/stage, provider, requested model/effort, start time, monotonic elapsed duration, running/cancelling/terminal state, bounded event summaries, usage and final result. Do not hold up reads behind the long-running controller lock. Poll a provider-written atomic progress projection under the trusted per-run record, without calling `Harness.state()` in a way that marks an active worker interrupted. Keep mutations serialised. No WebSocket service or task queue is needed.

Add cancellation only for a supervised active provider run, identified by run ID and protected by the same UI session/CSRF controls. Cancellation signals an in-process cancellation event/supervisor, not an arbitrary PID from a request. Cancellation must work while the workflow lock is held. During trusted application, report “finishing application” rather than killing a write. If reliable cancellation/descendant cleanup is not proven, withhold the control and block write-trial readiness until the necessary interruption behaviour is established.

### Approval digest

Extend the current canonical request with provider ID/version, requested model/effort and provenance, configuration/catalog revision and content digest, effective permission/tool/environment manifest, exact authorised repository identity/marker, candidate manifest, test resources/argv, output schema digest, timeout/output/resource limits, executable identity and accepted boundary version/capabilities. Bind semantic sandbox paths and mount mappings. Allocate transport directories deterministically from the reserved run or verify their approved template; a random path must not force silent rebinding after consent.

Recompute immediately after approval under the existing locks. Changes to any execution input require a fresh preview, including changing defaults away and back. Keep monotonic `approval_version` and add a monotonic configuration revision where needed. Do not change the existing reviewed-plan binding merely to add invocation settings: model selection cannot grant broader engineering scope. Revalidate authority-relevant configuration/profile identity again before result application.

### Evidence and untrusted input

Retain immutable `request.json`, validated result, schema/configuration digests, sanitised bounded JSONL event records, failure classification, final output reference, timestamps/duration, exit/signal status, repository/candidate manifests, diff and application journal. Record requested/actual model and effort independently, available token counts including partial usage, provider invocation identifier when reported, transport outcome and workflow outcome. Unknown actual metadata remains null with its source identified. Never convert “process exited zero” into “engineering accepted”.

Stream stdout/stderr with per-line and total limits while draining both pipes. Suggested initial limits reuse the current 4 MB event/final ceiling and 1 MB per-artifact ceiling, with a smaller bounded UI event tail. Fail on overflow rather than accumulating indefinitely. Store only approved event fields and sanitised summaries; command output and arbitrary stderr may include sensitive values. Do not persist unfiltered environment/configuration dumps, raw reasoning or raw model tool payloads. Escaped text rendering, size limits and path validation apply before output reaches reports or the browser. Sanitisation is supplementary to preventing secret access.

Validate the structured final response independently of Codex's schema generation. Use a strict validator for the existing small schema subset or justify one small standard dependency if needed. Reject missing/unknown fields, invalid types, duplicate keys/IDs, unsupported outcomes, malformed paths, unknown resolutions, oversize artifacts and result-declared source application. Require a completed successful turn, a zero process exit, valid output file integrity and no error/failure event. Treat unknown authority/tool events as a compatibility failure; benign new event types may be retained only through an explicitly reviewed parser policy. Preserve the existing findings and report contracts.

## 11. Failure, interruption and recovery

Extend the provider internally with a bounded supervisor while preserving `run(request)` as the workflow-facing contract. A narrow optional progress/cancellation context is sufficient; avoid a new execution framework. Use a wall-clock deadline, bounded output, process/resource limits appropriate to the fixture and reliable whole-boundary cleanup. Start a new process group, terminate then kill after a short bounded grace period, drain pipes and verify no descendants survive. A process group alone is insufficient if children detach; the accepted PID namespace/lifetime mechanism must close that gap.

Distinguish `provider-failed`, `authentication-failed`, `configuration-rejected`, `invalid-response`, `timed-out`, `cancelled`, `interrupted`, `unexpected-exit`, `boundary-failed`, `candidate-rejected` and `application-incomplete`. Persist the stage as blocked with the current run's evidence and partial usage. Do not retry, advance, apply incomplete candidates, reset source or change model/provider/effort. A syntactically valid partial final file is never sufficient after failure.

On UI/controller shutdown or crash, terminate the provider boundary. On restart, reconcile the persisted active run and journal under the existing locks. Never signal a recycled PID merely because an old JSON record contains that number. Owner recovery inspects evidence, confirms the live target state, explicitly resumes/replans and obtains another approval for any invocation. Preserve journals for partial multi-file application and require reconciliation before another run. Successful model findings resolution remains subject to existing independent review and closure rules.

## 12. Proportionate implementation phases

| Phase | Deliverable and likely files | Exit condition |
| --- | --- | --- |
| A — resolve boundary/configuration contract | Focused offline inspection and synthetic probes in existing execution tests; `isolation.py` and Codex helper assessment. Resolve socket prerequisite in an ordinary supported environment without host security weakening. Verify effective loader, native auth mechanism metadata and all tool surfaces. | Written exact runtime/configuration manifest. If restricted reads, scoped writes, tools or credential/network separation cannot be demonstrated, stop affected work and retain guard. |
| B — offline provider completion | `backends.py`, focused supervisor code if needed, `workflow.py`, `storage.py`; fake subprocesses, strict result/evidence parsing, configuration resolution and digest extension. Small versioned factory configuration. | Gate 1; no live enablement. Existing simulation and historical records remain compatible. |
| C — candidate and isolation enforcement | Reuse `repository.py`/`isolation.py`, controlled candidate collection and journaled application, exact trial eligibility, full boundary tests. | Gate 2 independently passes on the supported workstation. Known restrictions such as existing-file-only writes are explicit. |
| D — CLI/UI controls | `cli.py`, `web.py`, activity/preview/settings templates, minimal JavaScript and current tests. Progress, per-stage overrides, bound provider selection, interruption/cancellation and clear errors. | Fake-provider UI/CLI acceptance and ordinary regression suite pass. Independent integration/security review completed. No automatic enablement. |
| E — owner-authorised live acceptance | Separately approved Gate 3, then Gate 4, then Gate 5 with per-invocation approval. Update onboarding/architecture/security policy and reports to actual accepted capability. | Explicit owner gate decisions and final closure evidence. Other repositories remain blocked. |

Source changes should stay in the current modules unless the supervisor/configuration code has a clear cohesive reason for a small additional module. Preserve unrelated UI/dependency observations. Add no packages by default. Configuration/lifecycle fields are additive with legacy defaults; do not rewrite old reports, profiles or activities. Security-policy changes invalidate active process baselines through the existing explicit replan mechanism.

## 13. Verification and acceptance gates

Use the maintained `python -m pytest` entry point from `engineering-harness` in its existing prepared environment. Add focused cases to current modules and parameterise material boundary variations. No real invocation in the default suite. Keep account-dependent trials explicit and outside unattended tests. A skipped mandatory boundary test blocks acceptance even when pytest exits successfully.

| Gate | Required evidence | Passing decision |
| --- | --- | --- |
| 1 — offline implementation | Fake Codex records exact argv/stdin/environment. Exercise config precedence, per-stage overrides, authority independence from model, stale configuration/approval round trips, schema/final/events, errors/auth/quota failures, unknown/malformed output, overflow, deadlines, cancellation, crash/descendant cleanup and no fallback. Forge real requests for other paths, marked fixtures and context-only registrations and prove no provider launch. Preserve all simulated workflow/UI/repository regressions. | All applicable offline tests pass with no authenticated process. Record actual commands/results/duration. |
| 2 — local boundary | Credential-free synthetic files and commands exercise the **same resolved permissions, mounts and tool execution path** intended for the provider. Prove allowed reads/local tests as positive controls, denied unrelated repository/private activity/credential reads, read-only source immutability, exact scope enforcement, no target Git metadata or host sockets, blocked network and complete descendant cleanup. Exercise direct writes, Python/interpreters, patch/read/image routes if enabled, links, traversal, rename/delete, `/proc`/fd access and ignored/hidden outputs. Verify source drift and partial-application recovery. | Independent reproducible OS enforcement evidence, not mocked flags or agent statements. Every enabled tool route covered. CLI sandbox subcommand equivalence to exec tools must be established through supported implementation evidence; otherwise the relevant property remains blocked. |
| 3 — authenticated read-only | Following Gates 1–2 and independent review, owner explicitly authorises one fresh read-only factory-test invocation. Verify native ChatGPT authentication, exact requested model/effort or clearly absent actual metadata, schema/events, progress, independence and unchanged target. Request only harmless source investigation/structured reporting. | Owner records read-only acceptance. A model's assertion that it is sandboxed is not evidence. Failure does not trigger a retry or writes. |
| 4 — restricted write | Following read-only acceptance, owner approves a small candidate change to an already prepared ordinary file in factory-test. Verify enforced source scope, retained candidate/diff, target unchanged until trusted application, drift rejection, journal and accurate result. Test rejection variants offline rather than risking real private files. | Controlled application accepted with target Git state and unrelated files unchanged. No commit/reset. |
| 5 — complete engineering workflow | Through UI, separately approve planning, plan review, implementation, independent review, selected corrections if supported by genuine findings, acceptance and owner closure. Retain final reports, cumulative diff, local validation evidence and usage. | Owner closes the genuine task. No fabricated finding or forced correction cycle merely to exercise a stage. |

For Gate 2, put harmless distinct sentinels in a synthetic unrelated repository, synthetic private records and a synthetic credential home outside the allowed source/scratch. Verify they remain present on the host while tools cannot read them. Use a synthetic local listener and UNIX socket only, plus an isolated network topology if needed to distinguish routing failure from enforcement. No real service, public endpoint, private credential or hardware probe. Prove a working test connection from the trusted side when assessing network denial. Scratch writes must succeed while source/protected writes fail. Record error/exit outcomes and host-side before/after hashes. A namespace that never starts provides no denial evidence.

If full tool coverage cannot be independently established before an authenticated call, Gate 2 is incomplete and Gate 3 remains prohibited. Do not resolve that circularity with an authenticated “try it and see” session. Supported source-level/tool-dispatch evidence and credential-free execution of the same machinery are required, or the CLI route is blocked.

### Later genuine engineering demonstration

After the owner selects a small requirement grounded in factory-test's actual source, use an existing small pure function and prepared maintained test file to demonstrate a real behavioural correction, such as a clearly specified input edge case if applicable. Inspect the repository at that later stage rather than invent its current implementation. Keep the task offline and within the verified existing-file capability, with no dependencies or service/hardware interaction. Real agents must investigate, plan, implement and independently validate it; do not reuse `demo_result()` or its hardcoded greeting/findings. If review is clean, skip correction under the existing workflow. If genuine selected findings need correction, approve that invocation separately. Stop at owner closure. No demonstration is authorised by this plan.

## 14. CDX traceability, blockers and owner decisions

| Requirement | Existing foundation / planned completion | Acceptance |
| --- | --- | --- |
| CDX-001 | Complete current adapter, bounded supervisor, role prompt and structured transport; §§2, 5, 8, 10–11. | Gates 1, 3 |
| CDX-002 | Native ChatGPT login, trusted provider-only authentication resource, no token parsing/API fallback; §6. | Gates 2–3 |
| CDX-003 | Exact canonical factory-test plus registration/marker and identity rechecks for every invocation; §7. | Gates 1–3 |
| CDX-004 | Preserve `CONTRACTS`, physical source authority and context-only operations, independent of model; §§7–8. | Gates 1–2 |
| CDX-005 | Verified restricted read/write tools, possible minimal outer Bubblewrap, synthetic credential/private-file denial; §§4–7, 13. | Gate 2 blocks live use |
| CDX-006 | Provider networking distinct from all tool traffic, no host Git/sockets/external tools, no bypass; §§4–6. | Gates 1–2 |
| CDX-007 | Strict final schema, bounded sanitised events/errors, candidate validation and available usage; §10. | Gates 1, 3–4 |
| CDX-008 | Fresh ephemeral exec, explicit role/context, controlled configuration/discovery/tool surfaces; §§5, 8. | Gates 1–3 |
| CDX-009 | Reuse CLI selector, add UI selector, reject unauthorised controller calls; §§7, 10. | Gates 1, 5 |
| CDX-010 | Poll small trusted progress projection with identity/config/timing/events/state/usage; §10. | Gates 1, 3, 5 |
| CDX-011 | Classified failures/cancellation, whole-boundary cleanup and owner recovery without retry/progression; §11. | Gates 1–2, observed trial failures |
| CDX-012 | Per-run candidate, exact scope/protected/drift/type checks, trusted journaled application; §7. | Gates 1–2, 4 |
| CDX-013 | Later genuine task and real independent sessions through complete UI workflow; §13. | Gate 5 only |
| CDX-014 | Fixed factory-test boundary covers Nexus N3 Core and every other registration; §7. | Gate 1 negative cases, Gate 2 denial |
| CDX-015 | Factory default `gpt-6.1-sol`/medium, bundled evidence and explicit availability uncertainty; §9. | Gates 1, 3 |
| CDX-016 | Optional specialist settings separate from role/policy/authority; §9. | Gate 1 |
| CDX-017 | Per-invocation UI/CLI overrides with provenance, no default mutation; §§9–10. | Gate 1 |
| CDX-018 | Bind provider/model/effort/effective config/runtime/boundary and revisions in existing digest; §10. | Gate 1 stale/replay tests |
| CDX-019 | Requested/actual model/effort, duration, available usage and terminal outcome with null unknowns; §10. | Gates 1, 3–5 |
| CDX-020 | Reviewed versioned catalog, per-model effort validation, no speculative names or substitutions; §9. | Gates 1, 3 |

Outstanding blocking questions are:

1. **Effective installed configuration.** Complete the exact exec override manifest, verify loading/precedence and show that no personal, project, system or account configuration adds authority. Strict parsing alone is insufficient.
2. **All-tool auth/network isolation.** Demonstrate credential/private-file denial, provider process/socket isolation and disabled external tool routes using the same execution machinery. If any builtin bypasses the policy, retain real disablement.
3. **Runtime startup.** Diagnose the socket-directory prerequisite in a supported ordinary owner environment. Existing Bubblewrap namespace and HTTP test limitations remain distinct historical evidence. Do not change host security to manufacture a pass.
4. **Scoped writes.** Prove exact-file enforcement and compatible editing/testing. Refuse unsupported atomic rename/new-file/deletion requirements without broadening directories. If the selected task needs them, revise the plan before execution.
5. **Account model/auth availability.** Bundled `gpt-6.1-sol`/medium and owner login status are known. Authenticated workspace availability, actual model reporting and native auth refresh in the restricted runtime remain unknown until their authorised checks.

Owner decisions needed after review are approval of the staged implementation, the verified initial write-operation limits and demonstration task, and separate authorisation for Gates 3–5. The authorised repository path is already decided and needs no reconfirmation. Expansion to another path, alternate authentication/billing or another execution architecture requires a separate decision and acceptance activity. Until the blocking evidence is obtained, both interfaces must continue to refuse real execution.
