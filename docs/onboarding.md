# Team onboarding — N3 Software Factory CLI

This guide includes a disposable simulated walkthrough and a separately approved native engineering workflow for registered projects.

## 1. Prerequisites and setup

Supported initial platform: Linux, Python 3.11 or newer, Git, PyYAML 6.x, pytest 8–9 for verification, and setuptools 65+ with wheel available for local editable installation. Bubblewrap is an optional prerequisite for running the offline OS-boundary probe; it is required to establish the corresponding acceptance evidence. It may also require user namespaces enabled by the operating system. Do not change host security settings merely to obtain a passing test. No Windows support is claimed.

From the `engineering-harness` source root, create an isolated environment. Python 3.12.13 was verified locally; Python 3.11+ is supported. If `python3.12` is unavailable, install the distribution's matching Python and venv support first, or select an installed supported version. Do not inherit system packages; unrelated dependency conflicts in system Python should not be repaired by changing the factory's dependencies.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e '.[test,ui,ui-test]'
python -m pip check
harness --version
harness --help
python -m pytest
```

Provisioning downloads dependencies from the configured package source; tests do not download packages. For offline editable installation **after** the required packages have been provisioned in this isolated environment:

```bash
PIP_NO_INDEX=1 python -m pip install --no-build-isolation --no-deps -e .
```

Do not use `--system-site-packages`. If an existing environment inherited system packages, create a fresh isolated one. The CLI alone needs only the `test` extra for verification. The editable install keeps root-level governance definitions authoritative. Use `HARNESS_PROCESS_ROOT` or global `--process-root PATH` (before subcommands) for another trusted checkout, never arbitrary target configuration.

The default private data root is `~/.local/share/n3-engineering-harness`. For the walkthrough, use an isolated temporary directory and a fresh disposable target:

```bash
export DEMO_ROOT=$(mktemp -d)
export HARNESS_HOME="$DEMO_ROOT/workspace"
python examples/create_fixture.py "$DEMO_ROOT/target"
harness project register demo --repo "$DEMO_ROOT/target" --fixture
harness project list
```

The marker is a file named `.harness-disposable-fixture` at the repository root, containing exactly `N3 HARNESS DISPOSABLE FIXTURE v1` followed by a newline. The generator creates it automatically. For a separately prepared **disposable** repository with a committed HEAD, the exact marker command is:

```bash
printf 'N3 HARNESS DISPOSABLE FIXTURE v1\n' > "$DEMO_ROOT/target/.harness-disposable-fixture"
```

Creating the marker does not make a real repository safe to use as a fixture. Prefer the generator above, which refuses existing directories.

The fixture generator performs local Git init/add/commit **only in the newly created disposable repository**. It refuses an existing directory. Simulated walkthrough invocations perform no Git mutations. Genuine engineering preparation and accepted delivery use separate, explicit local Git approvals. Do not add the fixture marker to a real project or pass `--fixture` for real work. The default simulation is not an engineer and does not validate arbitrary target code.

## 2. Engineering walkthrough

We explore features and agree the Markdown requirements in ChatGPT, then hand the agreed file to the harness. The example uses a fictional requirement to change a greeting. Create an activity:

```bash
harness activity create demo greeting --name "Improve the greeting" --requirements examples/requirements.md
harness activity status demo greeting
harness activity next demo greeting --preview
```

Preview shows the proposed role, access contract, source revision, exact scope and outputs. No provider invocation occurs. To execute the next stage, run the following command and read the prompt. Type `APPROVE` only if you authorise that exact stage. Any other input declines it; non-interactive input never authorises execution. Each stage stops afterwards.

```bash
harness activity next demo greeting
```

Run the same command individually for **planning**, **plan-review**, **implementation** and **independent-review**, reviewing each report printed by the CLI before the next approval. The first two stages are read-only; implementation produces a synthetic change to `demo.py` only in this fixture. The review intentionally returns a synthetic regression and an optional observation. Check them:

```bash
harness activity findings demo greeting
harness activity decide demo greeting DEMO-01 --decision approve --reason 'Exercise the correction path'
harness activity decide demo greeting DEMO-02 --decision defer --reason 'Outside intended scope'
harness activity next demo greeting
harness activity next demo greeting
harness activity status demo greeting
```

The next two invocations are correction and acceptance review. Inspect the reports, changed paths and diff before closure. After `ready-to-close`, record your explicit decision:

```bash
harness activity close demo greeting --reason 'Accepted the simulated walkthrough only'
cat "$DEMO_ROOT/target/demo.py"
harness project status demo
harness recent
```

Expected final fixture greeting: `Hello, factory!`. There are six separate simulated run records. No actual model call or target test occurred; reports and closure must not be interpreted as genuine code acceptance. Source Git HEAD/index are unchanged by the harness. For genuine reviewed work the Manager can authorise a separate local commit after acceptance.

For manual handover, `harness activity create demo NAME` prints the activity directory. Place `requirements.md` there and run `harness activity seal demo NAME`. A later requirements revision must use `harness activity revise demo NAME --requirements FILE --reason '...'`; old versions are retained. For a question about a plan, record `harness activity feedback demo NAME --text '...'` and `harness activity replan demo NAME --reason '...'` before a new reviewed plan. Feedback after plan review invalidates its binding. Requirements or process changes require re-evaluation. Repository drift requires inspection and explicit replan; changes already present are protected. Never manually edit state or reports to bypass gates.

## 3. Documentation walkthrough

```bash
harness docs create demo greeting-guide --requirements examples/documentation.md
harness docs next demo greeting-guide
harness docs next demo greeting-guide
harness docs status demo greeting-guide
harness docs close demo greeting-guide --reason 'Accept simulated documentation'
```

Approve each invocation interactively. The demonstration drafts a tutorial, example and guide with the actual disposable source text and snapshot, then a scripted independent-review result. It explicitly marks the example as unexecuted. In future real operation, reviewers must verify actual claims and local examples. Drafts remain in the harness. To exercise a separate transfer into the disposable fixture, create a mapping:

```bash
printf '{"guide.md":"docs/greeting-guide.md"}\n' > "$DEMO_ROOT/mapping.json"
harness docs transfer demo greeting-guide --mapping "$DEMO_ROOT/mapping.json"
```

Review and explicitly approve the exact Markdown content and target path. This version permits only new Markdown files in a disposable fixture, not overwriting existing files or transferring executable examples. If the codebase changes, `harness docs status ...` warns about a stale snapshot; `harness docs replan ... --reason 'Refresh documentation'` starts a new reviewed revision, retaining prior artifacts.

## 4. Operational assistance without a repository

```bash
harness project register lab --context-only
harness ops create lab fictional-tunnel --requirements examples/operations.md
harness ops next lab fictional-tunnel
harness ops status lab fictional-tunnel
harness ops help lab fictional-tunnel --question 'Step 2: synthetic timeout. What should the fictional operator check?'
harness ops next lab fictional-tunnel
harness ops close lab fictional-tunnel --reason 'Human-reported simulated outcome only'
```

The guide is illustrative; do not execute its commands. The first invocation produces a guide and stops at human action. The help command records a redacted human question and prepares an assistance stage. The following approved invocation retains the previous guide and observations and produces simulated assistance. Only the operator can record external success; this walkthrough makes no such claim. Optionally request `harness ops review lab fictional-tunnel --text 'Review assumptions'` before closing and approve the next independent guide review. Use `harness ops note ... --text '...'` for lightweight progress. Never submit private keys, passwords, tokens, real endpoints or unsanitised configuration. There is no remote terminal or diagnostics facility.

## 5. Status, history and recovery

- `harness recent`: recent persisted actions across projects.
- `harness project status PROJECT`: project profile and activities.
- `harness activity|docs|ops status PROJECT ACTIVITY`: pending stage, findings, report paths, latest changed paths and evidence.
- `pause` and `resume --reason ...`: stop and resume the selected activity. Resuming does not execute an agent.
- `decide ... --decision approve|reject|defer`: record a finding decision. Rejected mandatory blockers do not become resolved. `proceed --reason ...` can decline nonmandatory corrections only after all such findings have recorded decisions; independent acceptance still follows.
- `replan --reason ...`: inspect and re-establish source/process baseline, preserving previous work and findings. `revise --requirements FILE --reason ...` also records a new owner brief.
- `abandon --reason ...`: close without acceptance. A failed/interrupted stage remains blocked; inspect `evidence/runs/`, `failure.txt` and any `application.json` journal before explicitly resuming/replanning. No automatic reset, cleanup, rollback, retry or progression.

The controller uses a workspace lock and per-user repository locks. Do not run external editors during an authorised write action; drift checks are conservative and multi-file application is not atomic. Real Codex execution is not enabled. The ordinary trusted Git reader expects a normal local checkout with a committed HEAD, no shared/linked worktree, partial clone, nested repository or unsupported filters/config. Unsafe layouts are refused. Ignore files are not treated as inspected source. The controller does not read arbitrary external links. Do not register sensitive real source during this walkthrough.

## 6. Process definitions and sharing

The root-level Markdown role descriptions, policies and templates are shareable governance. Workflow YAML is declarative within a narrow supported set of contracts: required roles, output names and review gates are invariant; safe extra outputs and stopping on a changes-required review may be configured. No arbitrary commands or permission overrides are allowed. Changes to process definitions trigger a new activity baseline and review. General process redesign requires a code/assurance revision, not a way to bypass safeguards.

Each project has `project.json`, `context/` for intentionally approved local Markdown extracts, and activity directories for engineering, documentation and operations. No complete business plan or credentials are required. State JSON is authoritative; `decisions.json` is a derived view. Reports are immutable run-versioned files. Each run stores the exact approved request (including relevant context and policy texts), structured results, source snapshots, and any diff/application journal. These are private local engineering records. Do not commit/share them by default; only the governance, source and agreed sanitised docs should be version-controlled. Users operate with their own local authorised account, paths and workspace. No central collaboration or identity service is implemented.

## 7. Restricted native workflow

1. Register the local project directory and commission an engineering activity. The directory can be empty, partially prepared or an existing checkout. Supply the requirements and any supporting direction.
2. Use **Settings** to assess and explicitly accept compatibility for the installed Codex. Assessment uses local diagnostics without a model turn. Each specialist also requires approval of the repository, effective policy, reviewed inputs, role and execution budget.
3. Approve planning and independent plan review separately. The plan should explain preparation, proposed modifications to existing work, local validation and the expected outcome.
4. Review and authorise Git preparation. A branch named `factory/<activity>` is proposed. Keep the current named branch when that is the intended delivery branch. An empty directory is initialised on the approved branch without staging its contents.
5. On the project page use **Project write compatibility** to assess and accept the target profile. Repeat it when the layout or installed contract changes. The diagnostics use a disposable replica. The target is used for source writes only after a separate implementation or correction approval.
6. Review independent evidence, try the software and raise questions or findings. The Factory reports actual validation and the basis for any limitations. Approval covers ordinary local troubleshooting within the specialist's role and scope.
7. Accept the deliverable after independent readiness review. Preview and approve the local commit separately. Supply an author name and email if local repository identity is unavailable. External publication requires separate authority.

Read-only roles inspect source and use scratch space for transient work. Write roles receive a directory grant and a reviewed file/directory scope checked against entry/exit evidence. Protected paths inside the scope remain protected unless explicitly included and justified in the reviewed plan. Retain reports and inspect reconciliation evidence after unexpected drift. The application preserves owner changes and requires explicit recovery for unknown or failed runs.

Use `harness settings codex-verify --project PROJECT` and `harness settings codex-accept --project PROJECT --assessment ID --reason 'Reviewed boundary evidence'` for project write compatibility. CLI engineering commands include `activity prepare-git`, `activity ask`, `activity direction`, `activity owner-finding` and `activity commit`.

## 8. Verification and independent review

From the repository root in the prepared local environment:

```bash
python -m pytest
```

The suite is maintained, deterministic, uses local disposable repositories and synthetic responses, and includes subprocess and browser-adapter tests. One Bubblewrap probe may skip if Bubblewrap/namespace support is unavailable; this is outstanding evidence, not acceptance. Failures are not accepted merely because most tests pass. For focused diagnosis: `python -m pytest tests/test_approvals.py` or another maintained test module. No package downloads, live tests, real Codex or remote Git actions are required. Review the [implementation report](implementation-report.md) for exact observed results and missing acceptance evidence. A fresh Codex review of the source is a separate development session, separate from testing the harness through its native provider. Use the [review brief](independent-review-brief.md).

## Optional N3 Software Factory UI

See [UI onboarding](ui-onboarding.md) for the optional dependencies, loopback launch, project selection, report review, feedback, approval and recovery walkthrough. The CLI remains fully supported.

Use `harness activity feedback-status PROJECT ACTIVITY FEEDBACK_ID --status resolved|deferred|open --reason '...'` to record feedback status. Historical command/option spellings remain accepted for compatibility. Repeating a finding decision is rejected; changing one requires a reason and remains in history. Deferred findings retain their evidence. Deferring a mandatory blocker does not permit acceptance. New feedback, reopened feedback or changed finding decisions after final engineering/documentation review require another independently approved review. Feedback remains available while paused; resume returns to the required review. Marking reviewed feedback resolved or deferred is administrative and does not create another review requirement or cancel a pending one. Every status change still invalidates outstanding previews. New substantive concerns must be added as feedback or reopened, rather than only entered in an acknowledgement reason.


## Historical B2 integration and developer interfaces

At the B2 milestone the CLI/UI remained simulated and the public Codex guard was unconditional. Current native admission is described below. Do not attempt login, target edits or live trials as part of setup.
The [B2 report](reviews_and_reports/2026-12-15-restricted-codex-b2-implementation-report.md)
records the successful owner B1 command probes and separate outstanding authenticated
gates. The [architecture](architecture.md#native-provider-and-persistent-repository-boundary)
describes settings, progress/cancellation and explicit reconciliation interfaces for
B3. The B3 interfaces below became the shared presentation contracts for current approved execution.

The [B2 corrections report](reviews_and_reports/2026-12-15-restricted-codex-b2-corrections-report.md)
documents the corrected recovery API. Under the controller guard, unknown cleanup
requires `confirm_processes_stopped(project, kind, activity, reason)` before
`reconciliation_preview(...)` can inspect source. Present the resulting preview,
then pass its digest and an owner reason to `reconcile(...)`. An inline stop flag
is no longer accepted by `reconcile`. Known cleanup and ordinary successful runs
do not require the stop-confirmation step. Between-stage drift enters the same
bound reconciliation/replanning route; generic replan/resume cannot bypass it.
The B3 CLI/UI use these same shared operations; see the commands below.

Installed versions are detected from the canonical standalone package and matched
to local compatibility evidence; application source contains no release allowlist.
Historical 0.177.1/B1 evidence is retained without becoming a new acceptance record.
Installed and project write compatibility require explicit acceptance. Each invocation also has a separate approval.

### Routine Codex upgrade procedure

Use the same `--home` workspace as the running factory and the prepared virtual
environment. Settings provides **Codex compatibility**, **Verify installed Codex
compatibility**, and an explicit acceptance form after a successful assessment.
Restart an already running UI once to load this factory code update. Subsequent
compatible Codex upgrades use verification directly without a factory source update.
Equivalent CLI commands are:

```bash
harness settings codex-status
harness settings codex-verify
harness settings codex-accept --assessment ASSESSMENT_ID --reason 'Reviewed local results and remaining inference limits'
```

Read the current result and its limitations before accepting. The CLI requires an
interactive terminal and the exact statement `ACCEPT`; the UI requires the same
statement and an owner reason. Verification never accepts itself. A failed or
incomplete assessment blocks compatibility acceptance and reports the failing
native check. When a runtime helper cannot start inside a nested command sandbox,
run verification from the ordinary prepared terminal; do not change host security
or count startup failure as a denied-access pass. A workspace under `/tmp` may also
prevent native helper alias creation; use the normal private factory workspace.

Diagnostics use disposable source, synthetic instructions and native permission
profiles, tool inventories, patch/filesystem helpers and strict negative controls.
They do not start a model turn or repeat the complete B1 command matrix. Unexpected
tool routes or policy/profile changes require the targeted additional verification
identified by the result. Enabled inherited MCP servers fail closed; empty tables
are never treated as proof that inherited entries were removed. Mandatory managed
policy is not silently overridden.

Successful unchanged compatible releases use this same procedure without factory
source modifications or a development activity. Evidence is stored as immutable
`evidence/codex-compatibility/ID/assessment.json`; separate owner decisions and their
timestamps are stored in `codex-compatibility.json`. Historical records remain.
Executable/package/companion identity, compatibility-contract or role-configuration
changes invalidate applicable approval. Preview-to-execution identity and acceptance
changes reject the invocation; obtain fresh compatibility acceptance and invocation
approval. No workflow state is adopted by compatibility acceptance.

Compatibility checks establish local interfaces and authority, not successful
authenticated inference. Account-derived policy/model readiness and the actual
structured response, execution events and usage remain separate native acceptance
evidence. Compatibility acceptance alone cannot expand the restricted activation scope.

Invocation preparation separately validates native policy for the actual cwd,
role, selected configuration and native ChatGPT context. One no-turn diagnostic
session checks effective restrictions, configuration layers, managed requirements
and account/workspace continuity. Only redacted fingerprints enter the existing
invocation approval. The immediate approval input reread reuses that bound evidence;
transport performs a fresh check and rejects changed or unknown policy before
supervision. This adds no owner approval and does not repeat the 37-check package
assessment. It does not change project trust or mandatory managed settings.

Exec ignores user configuration and user/project executable rules. The diagnostic
uses the shared native loader and accepts the relationship only when inherited
authority fields are fully masked by the explicit invocation configuration; all
discovered project layers, including disabled ones, are checked. UI/personality
settings and simple trust entries are allowed; unknown discovery/provider/feature
routes, unmasked permission entries, enabled or unknown MCP and unknown account
identity block preparation. A policy rejection requires a new valid preview and
the existing invocation approval, not another compatibility acceptance unless the
package/compatibility contract also changed. Account sign-in/repair remains an
owner operation; no credentials are read by the factory.

Maintained verification remains `python -m pytest` from this source directory with
the existing test/UI dependencies installed. Fake Codex tests require Linux `/proc`,
pidfds and subreaper support, and launch only trusted disposable Python fixtures.
For focused B2 diagnosis, run `python -m pytest -q tests/test_execution.py`. In a
restricted runner where HTTP TestClient startup stalls, run
`python -m pytest -q --ignore=tests/test_ui.py` for the supported subset and record
the missing HTTP coverage; this is not a full-suite pass. Run `python -m pytest -q`
from a normal terminal to obtain the missing full regression evidence. Do not
change dependencies, host security or test assertions to work around that stall.

## B3 CLI configuration, monitoring and recovery

Use the existing workspace and prepared environment. No additional dependencies
are needed. Settings commands inspect only local catalog/configuration evidence:

```bash
harness settings show
harness settings set --model gpt-6.1-sol --reasoning medium --expected-revision 1
harness settings set --specialist planner --reasoning high --expected-revision 2
harness settings set --specialist planner --reasoning inherit --expected-revision 3
harness activity next demo ACTIVITY --provider simulated --model gpt-6.1-sol --reasoning max --preview
harness activity next demo ACTIVITY --provider simulated --reasoning high
harness activity readiness demo ACTIVITY
harness activity progress demo ACTIVITY
harness activity progress demo ACTIVITY --watch
harness activity history demo ACTIVITY
```

Replace example revisions with the current revision from `settings show`.
Factory values are required; each specialist field can independently inherit.
Resolution is invocation override → specialist → factory. The catalog admits
`low`, `medium`, `high`, `xhigh`, `max`; it excludes `ultra`. Unsupported stored
choices and stale saves fail without migration/substitution. Saved configuration
changes invalidate invocation previews. Invocation overrides never save defaults.
`--backend` remains an alias for `--provider`; existing simulated scripts work.
`docs` and `ops` expose the same invocation, monitoring and recovery commands.
Codex inspection uses `--provider codex --preview` and may fail repository or
executable eligibility; `readiness` explains blockers without authenticated calls.
There is no executable real-provider approval during B3.

Run `progress --watch` in another terminal while an invocation owns the controller
guard. Ctrl+C stops monitoring. Where a native supervisor supports cancellation,
use the exact invocation identity returned by progress:

```bash
harness activity cancel demo ACTIVITY --run RUN_ID
```

A supervisor-not-ready error requires a later explicit retry. A cancellation
request is not confirmed termination. Inspect the terminal outcome and recovery
requirements; unavailable usage is unknown. Interrupting execution does not retry,
repair source or approve another stage. Simulation has no cancellable supervisor.

Ordinary success retains the next-stage approval. A deterministic unchanged
no-start failure permits `resume --reason '...'` and a fresh invocation approval.
If reconciliation is required, resume/replan cannot bypass it:

```bash
harness activity reconcile demo ACTIVITY --preview
harness activity reconcile demo ACTIVITY --digest PREVIEW_DIGEST --reason 'Adopt inspected source for new planning'
```

The second command requires interactive `APPROVE`, revalidates the preview, records
provenance and returns to planning with existing independent review requirements.
It does not reset, restore, stash, repair or accept source.

For **unknown process termination only**, source inspection is not permitted yet.
First verify all invocation processes stopped yourself, then run:

```bash
harness activity confirm-stopped demo ACTIVITY --reason 'How I verified all invocation processes stopped'
```

Type `STOPPED` for this separate statement. It is bound to the displayed run and
execution evidence, and performs no source inspection. Only afterward generate
the reconciliation preview and separately approve adoption with its own reason.
A live supervisor or changed evidence blocks the applicable action. Known cleanup
and ordinary between-stage drift go directly to reconciliation preview.

`history` reads only allowlisted stored evidence, with each text artifact displayed
up to 200,000 characters and truncation marked. Complete approval requests remain
available in the private evidence record. Do not publish private activity records.

## Native documentation and operational guidance

With current installed compatibility accepted, commission documentation or operational guidance through the project form and choose Codex in **Preview next action**. Read the authority and invocation limit, then explicitly approve that invocation. Documentation drafting, independent review and selected revision use read-only source access. Operational guidance, assistance and guide review use supplied context with no repository grant, shell tools or command networking. Humans execute external guide commands and supply observations. Context-only projects need no repository.

The CLI uses the same service. Create an activity with `harness docs create PROJECT ACTIVITY --requirements BRIEF.md` or `harness ops create PROJECT ACTIVITY --requirements BRIEF.md`. Inspect `harness docs readiness PROJECT ACTIVITY` or the corresponding `ops` command. Run `harness docs next PROJECT ACTIVITY --provider codex --preview`, then repeat without `--preview` to review and explicitly approve one invocation. Substitute `ops` for guidance. Existing finding decisions, revisions, observation/help/review and close commands retain their normal workflow gates. Every next invocation needs fresh approval.

An owner-controlled application reload is required to load changed application code. Compatibility fingerprints change with these corrections. Verify and explicitly accept current installed compatibility before native use. Engineering scoped writes additionally require current accepted target-layout verification. Documentation has no target write authority. PDF import requires the host tools listed in UI onboarding. Genuine specialist competence and authenticated operational acceptance remain separate obligations.

## Project development environments and human provisioning (ENV-01)

Open **Project settings** from the project, or **Project environment** within an activity. Project-specific configuration is separate from global Factory Settings. **Project development environment** applies to engineering and documentation specialists at every applicable stage. Operational guidance stays context-only. No host environment is inherited and command networking remains disabled.

Enter existing canonical executable search directories, narrow external dependency read locations, optional resource-location variables, diagnostic executable names and outstanding provisioning notes. Approve with a reason and `APPROVE`. Adding a runtime's `bin` to PATH does not grant filesystem access: also approve its narrow installation root. Never grant a home directory, another checkout, a general cache root, credentials or a private configuration directory. Internal `.venv`, `venv` and `node_modules` remain read-only; transient caches default to invocation scratch. Shared package caches and browser installations need their own narrow read grants. Resource variables are a fixed path-only allowlist, not arbitrary shell variables or loader options.

Use **Run diagnostics** explicitly in Project environment. These execute only the selected names with `--version` under the native read-only policy and consume no inference. Host availability, restricted startup and pending provisioning are separate facts. Diagnostic evidence records exact grants, environment, executable identities and native version. Re-saving after provisioning (including in-place package updates) increments the project environment revision; changed inputs make previous diagnostics historical and invalidate invocation previews. Root, selected executable, explicit resource-location and installation-marker identities are bound without crawling entire installed package trees. Save/refresh after every package update even if a directory's top-level metadata did not change.

CLI equivalents for inspection and explicit diagnostics:

```bash
harness settings environment-status --project PROJECT
harness settings environment-diagnose --project PROJECT
```

These do not install dependencies, approve compatibility or invoke a specialist. Version checks alone do not prove package completeness, test success or browser launch. Review separately approved local verification results. Installed Codex compatibility and project write-profile acceptance remain separate gates; a new `.venv` or `node_modules` changes the write layout and requires renewed write-profile verification/acceptance.

### New projects and manifests

1. Review the structured plan scope before implementation. It must include required manifests, lockfiles, ignore files and maintained tests. A Markdown plan amendment cannot add structured authority. Material changes use **Request revision / replan** with explicit instructions.
2. If manifests do not yet exist, provision the runtime first. Authorise implementation to create the manifests and ignore rules within reviewed scope. The specialist reports missing dependencies with `needs-clarification` and precise human setup instructions; its completed files, reports and stage remain retained. Do not run package installation speculatively against nonexistent manifests.
3. With the specialist stopped, the Manager provisions dependencies outside the Factory using their own approved package sources and authority. The Factory never starts package downloads or install scripts. Keep installed environments ignored before installation. Package managers may generate or update lockfiles; list those exact repository-relative paths in **Human provisioning files**. They must already lie within the reviewed scope and must not overlap protected pre-existing work.
4. Save/refresh the approved project environment after provisioning, including cache/browser resources and completed/outstanding setup notes. Run restricted diagnostics. Within the activity choose **Review provisioning**. Inspect exact source changes/content, unchanged Git identity and the environment. Supply a rationale and type `APPROVE`. This records human input without silently resolving the clarification, updates the expected source snapshot and returns a clarification-blocked activity to the same stage. It does not erase its original baseline, plan, findings or evidence, retry a failed process, waive compatibility or launch a specialist.
5. Re-verify and explicitly accept project write compatibility if its protected layout changed. Explicitly resolve the outstanding clarification after its prerequisites are complete, or use the eligible combined provisioning/resolution approval. Preview the next invocation and explicitly approve continuation. The specialist verifies the installed dependencies and continues its existing stage. Other source edits, Git changes, recovery failures or material scope changes retain their existing revision/reconciliation requirements. Review provisioning before attempting the next specialist preview; unexpected source drift still fails closed.

### Python example

The Manager can use ordinary local provisioning commands after a suitable manifest has been created and reviewed:

```bash
cd /absolute/project
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
# Or the project's documented pyproject.toml/lockfile installation command.
```

Set the executable search directory to `/absolute/project/.venv/bin`. Optionally set `VIRTUAL_ENV` to the canonical venv root. A system interpreter under `/usr` is covered by the existing system runtime policy; an interpreter installed elsewhere also needs its narrow runtime read grant. The controller checks external venv interpreter targets. Keep pip's writes in the Manager provisioning step; specialist checks read the installed venv. If no requirements manifest exists, first follow the new-project sequence above. Do not install unrelated system packages or use system-site-packages to mask missing requirements.

### Node.js example

For the installed Node 24 runtime, configure:

```text
Executable search directory:
/home/mike/.local/node/node-v24.23.0-linux-x64/bin

Approved dependency read location:
/home/mike/.local/node/node-v24.23.0-linux-x64

Diagnostic tools (separate lines):
node
npm
npx
```

On the verified workstation, npm's OpenSSL startup tries to read `/etc/ssl/openssl.cnf`; the native policy denies `/etc`. Keep that denial. The Manager may place a reviewed **public runtime configuration** copy in a dedicated per-project resource directory, approve that directory read-only and set `OPENSSL_CONF` to the copy's canonical path. Do not copy private keys, credentials or general `/etc` contents. This was required for the native npm/npx diagnostic here; the runtime-only Node version check was insufficient.

After the specialist has created `package.json` and ignore rules, the Manager runs `npm install` to establish the initial lockfile and installed dependencies, or `npm ci` when a current lockfile already exists, using the project's documented flags and approved package source. These are human operations, not specialist networking permissions. Review install scripts under that authority. Keep `node_modules/` ignored. Configure `node_modules/.bin` as an additional search directory when project-local tools need direct executable lookup. Its installation root is already read-only; external symlink targets require separately approved resource roots. Prefer project-local installed tools over `npx` commands that attempt downloads.

A provisioning cache can live outside the source tree. Grant only the project-specific cache location if later checks need to read it; do not make a shared cache writable to specialists. Where browser tests are intended to run within the restricted specialist environment, provision browser packages/binaries separately, grant the exact browser installation root and use path hints such as `PLAYWRIGHT_BROWSERS_PATH` or `PUPPETEER_EXECUTABLE_PATH`. Font configuration and font directories can likewise be approved as explicit resource paths; `/etc` remains denied. Browser profiles, downloads and test output belong in invocation scratch or other already reviewed writable source locations.

**Verified limitation:** the installed Chrome 151 binary fails during IPC initialisation under the current native command sandbox's socket restrictions, even when supplied as an approved runtime and launched with supported isolated-test flags. No network/seccomp protection was relaxed to work around this. Chrome version availability does not establish restricted browser-test capability.

**Human-led UI verification:** restricted specialist browser execution is not a mandatory Factory capability. The Manager may execute browser-dependent verification outside the restricted specialist environment using ordinary project development procedures.

Automated UI tests should focus on meaningful, repeatable functional behaviour. Visual design, layout, readability, usability, interaction quality and final product acceptance remain human responsibilities.

Record human-executed checks, results and observations against the relevant repository revision using the existing activity observation and acceptance mechanisms. Distinguish human verification from specialist-executed checks.

Unavailable restricted browser automation is not itself an application defect or a blocker to activity progression, provided applicable verification and acceptance obligations are addressed. Do not weaken execution security or introduce additional browser infrastructure solely to automate human-led verification.

## Manager editing of engineering plans (OA-21)

Open the current implementation plan and choose **Edit** before implementation has been authorised. The shared Markdown editor provides **Preview**, **Save revision** and **Cancel**. The editor displays the structured file scope, scope roots, adopted paths and proposed validation commands. Saving requires confirmation that these remain the structured authority. For material changes, Cancel and use **Request revision / replan**; editing Markdown cannot broaden filesystem permissions or change structured scope/commands.

Saving creates a Manager-authored report with its parent revision, preserves all previous reports and findings, supersedes current plan/validation assurance and command selections, adopts the current process baseline, and returns to **plan review**. Historical validation selections/assurance remain retained. The next specialist receives the amended plan. The Manager can commission independent plan review or use the existing explicit **Manager plan acceptance without independent review** preview and rationale. Git preparation, compatibility and implementation approval remain separate. The editor cannot reopen a running/failed process or edit plans after an implementation invocation has already been authorised. No Codex invocation is needed to edit, preview, save or cancel.


## Explicit clarification resolution and current activity guidance

A specialist can ask for an answer, a Manager decision or an external human action. The activity identifies the originating request and retained stage. Human actions show instructions and evidence-based completed/outstanding steps; a generic answer cannot resolve declared action prerequisites. For older narrative requests, **This request requires an action rather than an answer** lets the Manager classify the request using the original instructions and a reason.

For dependencies: install outside specialist execution using your own authority; refresh Project environment; run its configured diagnostics; review and accept exact provisioning changes; verify and accept write access if the protected layout changed; then explicitly **Resolve clarification**. Provisioning already accepted is not approved again. If every other prerequisite is already satisfied, the provisioning preview offers **Review combined provisioning and resolution**, followed by an explicitly labelled combined approval. Each path returns to the existing stage without launching work. Separately preview and approve the next specialist invocation.

Configured runtime-dependent native writes require current passing configured diagnostics. Missing/stale diagnostics do not block unrelated safe read-only explanations. Startup checks, dependency completeness, application validation and browser acceptance remain separate. Existing historical responses/provisioning are recognised as legacy resolution; the update does not reopen them or require retrospective approvals.

CLI decisions use the same controller. For example, inspect `harness activity confirm-provisioning PROJECT ACTIVITY --preview`, then supply its current `--digest` and `--reason` from an interactive terminal. Add `--resolve` to both preview and approval only when explicitly combining resolution. Otherwise use `harness activity resolve-clarification PROJECT ACTIVITY --preview` after remaining prerequisites. `respond-clarification` takes `--version` and `--text` for an answer/decision. `classify-clarification` additionally takes `--request-kind`, `--subject` and `--reason`. All continuations need a new invocation approval.

Reading state/status/history never performs interruption recovery. **Check interrupted run**, or `harness activity recover PROJECT ACTIVITY`, explicitly verifies an incomplete running record under the controller guard. A live matching supervisor prevents recovery. Unknown termination still requires the existing bound stop confirmation before source inspection. Cancellation is a request, not evidence that descendants stopped; reconciliation retains its separate approval and planning consequence.
