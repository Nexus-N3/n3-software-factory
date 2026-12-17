# Activity C — Native integration acceptance assessment

16 December 2026 · Assessment only · Software Factory real execution disabled

## Decision

**Do not enable the real provider yet.** The installed Codex CLI **0.177.4 is compatible with the inspected CLI/configuration surface used by the reviewed 0.177.1 adapter**, but complete native integration acceptance has not passed. A confirmed configuration defect exposes delegation tools on **both** versions despite `features.multi_agent=false`. This is not a demonstrated 0.177.4 regression.

A small native configuration change removed those tools in credential-free diagnostics. Configuration inheritance and authenticated-only capabilities need the remaining checks below. No architectural redesign, additional isolation layer or new application functionality is justified.

The owner reports that Settings was inspected and `factory-test / engineering / native-validation` was created. Those are useful preparation, not evidence that native execution, account availability or effective tool authority has passed. No existing activity was changed by this assessment.

## Scope, method and evidence

Reviewed the B1 repository verification record, accepted owner decision and integration plan v0.2, B2/B3 correction and final-review reports, and current configuration, provider, supervisor, controller and UI execution guards. Used the installed 0.177.1 and 0.177.4 executables, generated overrides from the **unchanged** `native_configuration()` function, native diagnostic commands and tagged upstream 0.177.4 source. The [upstream release record](https://github.com/openai/codex/releases/tag/rust-v0.177.4) identifies the release; observed local binaries and diagnostics establish the results here.

Factory `executable_identity()` was not weakened. For standalone configuration construction only, diagnostics supplied the installed executable path directly to the pure configuration builder. No factory invocation, ticket or activity approval was created with that diagnostic identity.

Evidence is retained at `/tmp/n3-activity-c-suk2_25l/`, including generated configurations/arguments, feature lists, bundled catalogs, prompt inputs, configuration responses, negative controls and synthetic boundary results. `evidence-sha256.json` records hashes of 60 evidence files. Reproduction drivers are `/tmp/n3_activity_c_probe.py`, `/tmp/n3_activity_c_prompt.py` (`--baseline` selects unchanged overrides), `/tmp/n3_activity_c_config_rpc.py`, `/tmp/n3_activity_c_strict.py` and `/tmp/n3_activity_c_auth_boundary.py`. These are temporary assessment probes, not new maintained infrastructure.

Native prompt construction needed an empty temporary Codex home outside `/tmp` so the installed runtime could create its supported helper aliases. Those homes were created under the writable factory workspace and removed afterward; **zero remain**. Diagnostic source and evidence stayed in disposable locations. Approved ordinary-host diagnostic runs overcame the runner's nested sandbox limitation without changing host permissions, mounts or security settings. No model turn or authenticated specialist ran. A public source archive was downloaded to `/tmp`; no dependencies were installed.

Only this report was added to the maintained application for Activity C. Registered repositories, application source/tests, policies and previous reports were not modified. No real credentials were inspected, extracted, copied or exposed. No commit, push, merge or deployment occurred.

## 1. Version compatibility

Installed path:

```text
/home/mike/.codex/packages/standalone/releases/0.177.4-x86_64-unknown-linux-musl/bin/codex
codex-cli 0.177.4
binary SHA-256:   3a06dba71debee8e224a2456767df20081b94478eae5341af05a8ba5f132885f
manifest SHA-256: dad7f610c32636633f7be7e0087126c1ec92f8cee3d175c38b4a9a8e70a6fb16
```

The retained 0.177.1 binary hash is `601d7a778446c76f8d1df3521d5a72b4a302fd758785f07d533e6ae185230b40`, matching the earlier review record. Both standalone manifests use `entrypoint = bin/codex` and the same platform/layout shape. The factory accepts the retained 0.177.1 identity and rejects 0.177.4 with “Only reviewed Codex CLI 0.177.1 package is supported”. That rejection is an intentional gate, not evidence of CLI incompatibility.

| Used feature | Actual evidence and assessment |
| --- | --- |
| Non-interactive execution | Installed `exec --help` advertises stdin prompt `-`, `--json`, explicit cwd/model and output options. Tagged exec source retains the non-interactive thread/turn path. No inference was attempted. |
| Native permission profiles | Generated `default_permissions` / `permissions.factory-role` parsed on both versions. Native prompt construction projected the read-only rules; a targeted 0.177.4 sandbox command ran under the generated profile. |
| Configuration overrides | Generated literal TOML tables were accepted. Native strict startup rejected unknown file **and** override fields on both versions. `-c` is advertised as deprecated but remains supported; no adapter rewrite is required solely for that warning. |
| Ephemeral sessions | Installed help and exec source retain `--ephemeral`; the adapter uses a new exec, not resume/fork. Debug prompt construction is also ephemeral. No genuine exec session-persistence result is claimed. |
| Structured responses | `--output-schema` and `--output-last-message` remain advertised and wired through tagged exec source. Backend exact-field/type/result validation remains present. End-to-end model/schema compliance remains live acceptance. |
| Execution events | 0.177.4 source retains the consumed `thread.started`, `turn.started`, `turn.completed`, `turn.failed`, item and error JSONL shapes. Completion usage retains input/cached-input/output token fields. Extra usage fields can be ignored by the existing bounded projection. Actual inference events remain unobserved here. |
| Model/reasoning | Both bundled catalogs contain `gpt-6.1-sol` with the factory's admitted low/medium/high/xhigh/max efforts. The selected model's only catalog difference is priority; shell, patch, tool-mode, delegation and reasoning metadata match. `ultra` remains excluded. Account entitlement is not established by a bundled catalog. |

These are CLI, parsing, source and no-turn runtime compatibility results, not a blanket authenticated execution certification. Relevant implementation contracts are in the tagged [exec implementation](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/exec/src/lib.rs) and [JSONL event types](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/exec/src/exec_events.rs).

### Proportionate routine-upgrade mechanism

Replace the single literal version check, when separately authorised, with a **small explicit reviewed-version allowlist** for the existing adapter contract. Initially retain 0.177.1; admit 0.177.4 only with the completed acceptance record. Derive reported version from the validated manifest instead of returning a hardcoded 0.177.1 identity. Preserve canonical package/entrypoint checks and executable/package hashes at preview and use.

For subsequent routine upgrades, record version, target, binary/manifest hashes and a short compatibility result covering used flags, strict generated configuration, selected bundled model metadata, effective tools and relevant native boundary changes. Compare this contract, rather than requiring a full application redevelopment or repeating every successful B1 command. A changed tool route or permission implementation triggers only its relevant additional probe. Unknown versions, unsupported layouts and contract changes remain blocked. An in-place binary/package change must continue to invalidate prior approvals. Do not replace validation with an unrestricted version range or “latest” acceptance.

## 2. Effective configuration and inheritance

Generated overrides retain native OpenAI provider selection, forced ChatGPT login, disabled web search, fixed role permissions, command networking disabled, scratch tool HOME/TMPDIR, no inherited tool environment, controlled Git environment, and disabled apps/plugins/hooks/image viewing/shell snapshots. The provider environment retains the native authentication home; it does not contain API-key fallback or an inherited agent socket.

Six generated configurations—planning, implementation and guidance on each version—passed native strict startup validation. Planning/documentation/review roles map to repository read access; implementation/correction map to repository-directory write access. Git metadata and existing environments retain read-only subrules, with scratch writes separate. Context-only configuration grants no repository access and disables shell tools. These parsing results do not newly prove every role's model-facing enforcement.

The successful native planning prompt included the synthetic repository's `N3_ACTIVITY_C_ENGINEERING_INSTRUCTIONS` marker, the expected source-read/scratch-write boundary and the selected role profile. Thus the restrictions did not remove applicable repository engineering instructions. `--ignore-rules` concerns user/project executable command-policy files, not AGENTS.md. Tagged [exec loading](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/exec/src/lib.rs#L430) and [configuration layer selection](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/config/src/loader/mod.rs) distinguish these mechanisms.

**Empty tables do not erase inherited tables.** A synthetic trusted user/project configuration supplied two inert MCP entries (`/bin/false`) and `multi_agent_v2=true`. With the factory's overrides, native `config/read` retained both enabled MCP entries and the newer delegation flag, on both versions. No thread or turn was started by that RPC diagnostic, and no external server was contacted.

This RPC uses app-server loading, **not exec's `--ignore-user-config` loader**, so it is not proof that the factory loads those synthetic user entries. Source confirms that exec empties the user layer, while project discovery and managed requirements/configuration remain separate; managed settings can outrank CLI settings. The confirmed result is merge semantics, not an observed production MCP escape. The actual exec path's managed/account/project composition remains an acceptance condition. Empty `mcp_servers={}` alone must not be cited as suppression proof. The tagged [merge implementation](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/config/src/merge.rs) recursively overlays tables rather than clearing them.

Native permission profiles also must remain effective rather than being displaced by inherited legacy sandbox configuration. Native documentation explicitly distinguishes these settings; validate the effective profile, not just successful parsing of its definition. [Permission profile contract](https://learn.chatgpt.com/docs/permissions).

## 3. Tool authority and confirmed correction

### C-001 — Delegation remains enabled — confirmed, acceptance-blocking

**Affected factory source:** `src/engineering_harness/configuration.py`, `native_configuration()` feature overrides.

On both installed versions, the unchanged generated planning configuration produced this direct no-turn inventory:

```text
functions.exec, functions.wait, functions.request_user_input_async,
functions.list_agent_models, clock.sleep,
collaboration.followup_task, collaboration.interrupt_agent,
collaboration.list_agents, collaboration.send_message,
collaboration.spawn_agent, collaboration.wait_agent
```

The Code Mode declarations additionally expose `apply_patch`, `exec_command`, `write_stdin`, MCP resource selectors and `clock__curr_time`. These are actual native prompt projections, not inferred from the feature listing.

The bundled model selects `tool_mode=code_mode_only` and `multi_agent_version=v2`. The legacy `multi_agent=false` feature does not override that model-selected runtime; `agents.enabled` defaults to true. This explains the available spawn route without using `ultra`. Tagged [model/runtime selection](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/core/src/config/mod.rs#L1870) and [tool registration](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/core/src/tools/spec_plan.rs#L912) support the observation.

**Smallest verified remedy, diagnostic only:** add native `agents.enabled=false` and `features.multi_agent_v2=false`, retaining the existing legacy disable. The two settings removed `functions.list_agent_models` and the entire collaboration namespace on both versions; Code Mode, shell/patch declarations and repository instructions remained. No agent was spawned during either inventory diagnostic. Apply this through a separately approved integration correction with focused regression coverage; do not implement a replacement delegation controller.

### Remaining tool conditions

| Route | Assessment |
| --- | --- |
| Shell / persistent command sessions | Available through Code Mode. Existing native role permissions still govern command execution. B1 command evidence is retained; targeted new authentication-route evidence is below. |
| Code Mode | Selected by bundled model metadata even when its optional feature default is false. Its script environment advertises no direct Node/filesystem/network API; nested native tools remain the authority-bearing routes. Do not assume disabling an optional flag removes a model-selected tool mode. No new JavaScript runtime or isolation layer is recommended. |
| Apply patch / filesystem helpers | Advertised even for the read-only role. Advertisement is not write authority: tagged handler source prepares native filesystem matching and approval requirements. Actual read-only denial and write-role restrictions through this model-facing route remain to be demonstrated with synthetic targets. B1 shell CRUD alone does not establish that result. [Patch handler](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/core/src/tools/handlers/apply_patch.rs). |
| Hosted search, apps, plugins, hooks, image viewing | Explicit factory disables remain present; no corresponding named external tools appeared in the empty-home prompt inventory. Generic MCP resource selectors still appeared, so server/loading authority must be checked separately. |
| Authenticated-only tools | `image_generation` remains true in the native feature listing and is not explicitly disabled by the factory. Tagged registration conditions include provider/authentication capability, so absence from an unauthenticated inventory is insufficient. This is a confirmed suppression omission, **not an observed unauthorised image call**. Explicitly disable this unnecessary capability in the same narrow configuration correction, then verify the authenticated effective inventory before inference. Other enabled UI/browser feature flags alone do not prove that those tools are exposed in exec. |

For inherited servers or mandatory capabilities that cannot be suppressed by native settings, fail closed and identify the specific conflict. Do not silently override managed policy, trust a project, remove engineering instructions, or introduce another isolation service to make the check pass.

## 4. Authentication boundary

The intended separation is appropriate: the trusted CLI uses native ChatGPT authentication, while model commands receive the restricted filesystem/network profile and a scratch-only environment. Tool HOME is not the authentication home. A helper-subtree read grant does not grant the entire Codex home. Source inspection retains the exact executable/helper grants, no whole personal home or global `/tmp` grant, and `network.enabled=false` for commands. Command networking restrictions do not themselves disable hosted/provider or MCP tools; those require the separate capability checks above.

A targeted **0.177.4 credential-free native command** used a newly created synthetic `auth.json`, an unrelated synthetic provider process holding that file open, and an environment containing only known synthetic values. It ran under the generated planning profile. Actual results:

- Native command startup succeeded, exit 0.
- Tool HOME equalled scratch; `CODEX_HOME`, API-key variables and the synthetic provider-token variable were absent.
- Direct access to the synthetic auth file was denied/hidden (`ENOENT`).
- The live synthetic provider process identity was not visible through sandbox `/proc`. Its environ/root/fd routes therefore were not reachable through that identity; the probe did not claim three separate successful read-denial attempts.

Only synthetic files and the known synthetic process identity were candidates. No real provider environment, real authentication store or arbitrary process credential data was read. This strengthens the command boundary evidence without repeating the B1 repository command matrix. It does not prove every model-facing helper, alias/hardlink route, socket route or authenticated capability.

**Checks that need native account access, but not a specialist/model turn:** confirm the selected native login mode, effective managed/account configuration and actual permitted model list using redacted native diagnostics. Do not dump account configuration or inspect token contents. Account-derived tool changes should be established before a model receives a turn.

**Checks that genuinely need an authenticated model turn:** successful use of the requested model/reasoning by the signed-in account; an actual fresh ephemeral invocation producing the required structured result, completion events and usage; and the resulting engineering evidence. Reported actual metadata may legitimately remain unknown if the event stream does not report it. There is no need to read credentials to establish any of these results.

## 5. Retained B1 evidence and actual verification results

The [B1 repository verification record](2026-12-15-restricted-codex-b1-repository-verification.md) retains the owner's successful `/tmp/n3-codex-b1-bs9amnmi/results.json` result, SHA-256 `23088aa228f7ad9ae0e9a6308c50cb7384c3c1a5ceb2ac86bae8265ddfbfd644`: **31/31 read-only-before, 44/44 write, 36/36 read-only-after**, unchanged Git/environment/private sentinels, persistent intended source changes and the network positive control. Activity C did not rerun or overwrite that evidence, revisit exact-file mounting, or relabel historical results as new 0.177.4 measurements.

| Activity C verification | Actual outcome |
| --- | --- |
| Installed version/help and package identity | 0.177.4 observed; manifest/layout read; factory version gate still rejects it |
| Strict startup with generated overrides | **6/6 passed**, three role configurations on two versions |
| Native feature projections | **6/6 passed**; corresponding version projections identical |
| Bundled catalog diagnostics | **2/2 passed**; selected model differs only in priority |
| Strict unknown-field controls | **4/4 rejected as expected**, file and CLI override on each version |
| Unchanged planning prompt/instruction/tool projection | **2/2 passed**; delegation exposure confirmed |
| Proposed native delegation disables | **2/2 passed**; collaboration tools absent, instructions preserved |
| Synthetic inherited-table config/read | **2/2 responses obtained**; MCP/new delegation settings survive empty/partial overrides; loader limitation stated above |
| Targeted 0.177.4 synthetic auth command boundary | **Passed**, four reported checks, exit 0 |
| Public backend disabled guard | Direct `CodexBackend.run({})` raised the unconditional disabled exception; no subprocess launched |

Initial prompt attempts failed at the nested runner's masked daemon directory, then at unavailable helper aliases under a `/tmp` Codex home. These were startup failures, not permission-denial passes. Supported helper creation in a temporary workspace home and ordinary-host diagnostic execution produced the subsequent successful results. An initial RPC-driver teardown timed out after obtaining its response; the diagnostic cleanup was corrected, its own leftover process stopped, and both versions reran successfully. These were diagnostic-environment/driver issues, not changes to factory code.

No application regression suite was rerun for this report-only assessment; B2/B3 offline results retain their original scope. No authenticated exec, actual response-schema acceptance, browser acceptance or complete native-tool enforcement pass is claimed.

## 6. Required corrections, blockers and minimum authorisation sequence

Required implementation work is narrowly bounded: correct native delegation suppression; explicitly disable the unnecessary authenticated image capability; and, after compatibility acceptance, admit the reviewed installed version through a small version allowlist while preserving package/hash validation. The synthetic remedy is evidence for a correction, not an applied correction. Functional development remains frozen.

Remaining blockers are: that unapplied configuration correction; unaccepted installed-version identity; effective **exec** managed/account/project loading and forbidden-tool suppression; the remaining model-facing patch/helper authority checks; and native account/model/protocol acceptance. Actual use of 0.177.4's write role remains later bounded write acceptance, not a prerequisite to performing unrelated write work now. No native escape or real credential exposure was observed.

The minimum sequence for the first genuine read-only planning invocation is:

1. **Approve and independently verify the narrow integration corrections.** Preserve the live guard while validating the final generated configuration and version allowlist. Add focused regression evidence that the actual selected model's tool inventory contains no delegation or prohibited authenticated tool route. Preserve approval bindings, supervisor, cancellation and explicit recovery.
2. **Close the remaining credential-free/native-policy checks.** Verify final exec inheritance and role authority in the normal terminal using synthetic private resources and only the unverified tool routes. Obtain redacted native account/policy/model metadata without a model turn. Stop on any unexpected mandatory capability or legacy-profile substitution. Do not repeat the successful B1 command matrix merely to accumulate results.
3. **Separately authorise activation of the existing provider path for one read-only planning run.** Current backend, CLI, readiness and web worker deliberately block real execution; a Settings selection cannot enable them. Activation requires an explicit, reviewed owner decision after the preceding gates, not a test subclass/private `_transport()` bypass. Keep the canonical `factory-test` restriction, fresh exact-input approval, requested model/effort, timeout/output bounds, source-read/Git-read-only profile and supervisor controls. Do not authorise implementation, correction or automatic progression.
4. **Preview and approve `native-validation` planning against its current inputs and repository evidence.** If the activity's creation-time baseline changed, use existing explicit drift/recovery mechanisms; do not adopt changes implicitly. The single approved planning run can itself establish account model/reasoning availability, authenticated structured response/event/usage compatibility and useful planning evidence. A redundant authenticated “hello” specialist is unnecessary. After terminal cleanup, verify unchanged maintained source/Git, validate the assessment/plan, retain unknown metadata honestly, and stop for the next owner decision.

The outstanding B3 HTTP/browser verification remains separately recorded. Launching the application and inspecting Settings does not establish that coverage. Complete it before relying on the UI for genuine invocation approval, or separately choose the existing reviewed CLI for the first bounded planning acceptance. This is a retained limitation, not a new UI defect.

**Recommendation:** retain unconditional Software Factory disablement, approve only the small integration correction and remaining focused acceptance work, then decide separately on the one read-only planning invocation. This report grants no execution authority. No further work was undertaken after producing this assessment.
