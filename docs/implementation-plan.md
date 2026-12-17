# Engineering Harness — Initial Implementation Plan

| Field | Value |
| --- | --- |
| Version | 0.3 |
| Date | 12 December 2026 |
| Governing specification | Engineering Harness Requirements v0.6 for the initial harness; owner-requested UI extension in Section 12 |
| Status | Proposed for owner and independent plan review; implementation not authorised |
| Initial platform | Local Linux workstation |
| Delivery | Standalone Python source repository as a ZIP; separately gated local N3 Software Factory UI extension |
| Initial validation | Local only; simulated agents and disposable repositories |

**Revision 0.3:** Adds the owner-requested N3 Software Factory UI as a separately gated implementation phase (P6), using FastAPI, server-rendered HTML, CSS and minimal JavaScript. Adds recent activity, project status, workflow initiation, report review, feedback, findings, decisions and execution visibility. Retains the CLI, independent governance files, shared execution engine and all existing restrictions. The UI is an extension to v0.6, which excludes a web UI from the initial harness delivery; its supplemental scope and acceptance criteria are defined in Section 12. No implementation or real backend execution is authorised by this revision.

**Revision 0.2:** Incorporates the owner-agreed separation of engineering process definitions from execution. Restores visible root-level agents, policies, workflows and templates; introduces narrowly scoped declarative workflow definitions and a separately configurable private workspace. Retains the same requirements, execution restrictions, local validation boundary and initial delivery scope. Implementation is not authorised.

## 1. Assessment and objective

The approved direction is a competent engineer operating within a defined process, and a software factory that reduces the human effort spent coordinating and executing software engineering. Feature exploration, product direction and requirements remain human-led in ChatGPT. The harness begins at the handover of an agreed Markdown brief. It owns the execution process and activity records, not the product direction or the target application's runtime.

The initial implementation shall support all three workflows in v0.6:

- Engineering: repository assessment, plan, plan review, implementation, independent review, selected corrections, acceptance and closure.
- Documentation: codebase-derived tutorials, practical examples and guides, independently reviewed and optionally transferred to the target repository.
- Operational guidance: a human-supplied need, practical instructions, contextual troubleshooting and human-reported closure, with no automatic external action.

### 1.1 Assessment baseline

The complete v0.6 specification has been examined (96 requirements and 21 acceptance criteria). Its SHA-256 is `d6130f6f49a0f53db7b29b388419861856791c8237907d907c099e4844019027`. No existing harness source repository or implementation has been supplied; the plan assumes greenfield development in a standalone repository. The specification remains authoritative. No target project source or existing development branch needs to change to build the harness.

The current authoring environment exposes Python 3.13, Git and pytest. Codex and Bubblewrap were not found on PATH. The user's Linux workstation, its namespace policies, installed Codex version and Business authentication are not available for inspection here. No actual isolation capability, account access or integration has been demonstrated. These limitations inform the implementation and subsequent local verification gates.

### 1.2 Success and non-goals

Deliver a small CLI that manages real activity records and safely exercises the complete process with simulated agents. Provide a narrow, documented Codex integration candidate that remains disabled for live use until a separate local verification activity. An offline test pass is not equivalent to a working authenticated software factory.

The initial harness (P1–P5) remains CLI-first, with no web UI or continuously running service. P6 adds only a user-started, loopback-only browser interface as a separate delivery; do not build a database, hosted service, scheduler, agent marketplace, automatic roadmap generation, remote infrastructure manager, cloud integration, automatic publication, custom test framework or general-purpose workflow language. No concurrent agent execution is needed. No Windows support is claimed initially. Do not touch N3 Core or other real target repositories during the initial implementation or validation. No real Codex calls, login attempts, live services, hardware, remote Git operations or deployments.

## 2. Recommended architecture

The harness consists of two deliberately separated core layers and a separately gated presentation layer:

| Layer | Responsibility | Maintained in |
| --- | --- | --- |
| Engineering process | Roles, engineering principles, review and testing policy, workflow stages and transitions, deliverables and report templates | Human-readable governance files (`agents/`, `policies/`, `workflows/`, `templates/`) |
| Process execution | Load and validate definitions, enforce mandatory controls, prepare approved invocations, enforce permissions, manage state and findings, validate outputs and collect evidence | Python application (`src/engineering_harness/`) |
| N3 Software Factory presentation (P6) | Portfolio overview, project and activity navigation, document review, feedback, approvals and run visibility | Local FastAPI UI, server-rendered HTML templates, CSS and minimal JavaScript |

Project context and activity records are neither global process definitions nor executable code. They belong to the private, configurable harness workspace.

The initial CLI executes one approved stage at a time. Keep application operations callable independently of terminal input/output so the UI can invoke the same controller, without a second workflow or approval implementation. A small deterministic controller interprets the approved workflow definition and owns authoritative state transitions. Agents provide reports and proposed findings; they do not control state, permissions or approvals. Ordinary changes to role instructions, templates and workflow composition within the supported stage contracts must not require changes to the execution engine. New execution capabilities or changes to mandatory safeguards require normal reviewed software development.

```text
Human / ChatGPT -> Markdown requirements or brief
                          |
                          v
                  CLI and approval gate
                          |
                Workflow controller <---- Versioned workflow definitions
                          |                Roles, policies, templates
                          |                Approved project context
                          |
              Execution request + bounded authority
                          |
              Agent provider (one invocation)
                /                       \
       Scripted fake                 Codex adapter
       offline mode                  disabled initially
                \                       /
                 Result + evidence + candidate changes
                          |
              Validate artifacts / scope / snapshot
                          |
            Local activity record and decision summary
                          |
               STOP: next action requires owner
```

The target repository is an input and, for specifically approved write stages, a destination for controlled changes. It never contains harness state or reports by default. Local operational guidance requires no Git checkout.

### 2.1 Technology decisions

| Area | Proposed initial choice | Rationale |
| --- | --- | --- |
| Language | Python 3.11+ | Familiar, suitable for local CLI and subprocess integration; use standard library first. |
| CLI | argparse | No CLI framework or additional core runtime dependency. |
| Local UI (P6 only) | FastAPI, Uvicorn, Jinja2 templates, basic HTML/CSS and minimal vanilla JavaScript | Optional UI dependencies; no SPA framework, Node build pipeline, database or external asset service. Use a small Markdown renderer with raw HTML disabled and safe links. |
| Configuration | JSON for project profiles and runtime state; YAML for workflow definitions; TOML for Python packaging | JSON is suitable for generated records; YAML makes the human-maintained process easy to inspect and review. Use one established safe YAML parser (PyYAML), with no custom tags, duplicate keys or implicit execution. |
| Workflow | Small declarative YAML definitions interpreted by a deterministic controller | Explicit stages, permitted transitions, role references and required deliverables are visible outside Python. A fixed set of supported stage contracts and mandatory safeguards bounds what definitions can request. No general-purpose workflow DSL. |
| Role/policy text | Markdown | Easily reviewed and updated by the team. No dynamic skill loading or mandatory modifications to target AGENTS.md. |
| Activity state | Versioned JSON and Markdown artifacts | Human-readable, portable, no database. |
| Tests | pytest, development dependency only | Ordinary maintained test entry point, no bespoke runner. |
| Agent integration | Codex CLI candidate behind one provider interface | One-shot stages fit subprocess execution; avoids introducing an SDK dependency before need is demonstrated. |
| OS isolation | Evaluate a minimal Linux namespace sandbox, preferably Bubblewrap | Existing OS mechanism instead of writing a sandbox. Actual enforcement must be demonstrated; unavailable capability blocks affected execution. |
| Git mutation | None through harness in the initial release | Optional local commit is deferred; the owner may commit manually outside the harness. Read-only inspection only. No commit command advertised. |

The single YAML parsing dependency is justified by making the process a separately maintained organisational asset, as agreed in the plan review discussion. Use a small validated schema and a fixed set of execution primitives rather than a general workflow framework. JSON remains the format for machine-written project and activity records. No second backend, database or plugin architecture is justified at this stage.

### 2.2 Proposed source layout

```text
engineering-harness/
  AGENTS.md
  README.md
  pyproject.toml
  .gitignore
  agents/
    planner.md
    plan-reviewer.md
    implementer.md
    independent-reviewer.md
    corrector.md
    acceptance-reviewer.md
    documentation-creator.md
    documentation-reviewer.md
    operational-assistant.md
  policies/
    engineering.md
    scope.md
    review.md
    testing.md
    approval.md
    security.md
  workflows/
    engineering.yaml
    documentation.yaml
    operational-guidance.yaml
  templates/
    requirements.md
    implementation-plan.md
    implementation-report.md
    review-report.md
    corrections-report.md
    operational-guide.md
    closure-report.md
  projects/                        # optional local workspace; ignored by Git
  docs/
    requirements-v0.6.md
    implementation-plan.md
    architecture.md
    onboarding.md
    implementation-report.md
  src/engineering_harness/
    cli.py
    projects.py
    workflow.py
    storage.py
    repository.py
    execution.py
    isolation.py
    backends.py
    web/                         # P6 only: presentation adapter
      app.py
      templates/
        base.html
        dashboard.html
        project.html
        activity.html
        review.html
        settings.html
      static/
        css/factory.css
        js/factory.js             # only if needed for run progress
        images/                   # approved Nexus N3 brand assets
  tests/
    fixtures/
    test_workflow.py
    test_approvals.py
    test_repository.py
    test_execution.py
    test_cli.py
    test_web.py                   # P6 only
```

The named files express the intended separation of responsibilities, not a requirement for a Python module or separate template for every operation. Combine implementation modules or reuse templates where that makes the application simpler. The root-level governance files are the authoritative, version-controlled process definitions. Do not maintain a second editable copy under `src/`.

The initial delivery is an installable local source checkout. Resolve the governance root from the installed checkout or an explicitly configured process directory, never from the target repository or arbitrary current working directory. Document the portable setup and fail clearly if required definitions are missing. If installed distribution support needs bundled defaults, derive them from the authoritative files during packaging; do not introduce a separate governance synchronisation mechanism. The runtime workspace is configurable independently (`--home PATH` or a documented environment variable), with one private user-local default. An owner may choose the local harness checkout as the workspace root, using the ignored `projects/` and `locks/` paths. Never store active records inside the installed Python package or inside a target repository. No actual project profiles, credentials or private activity records are shipped.

### 2.3 Runtime workspace

```text
<harness-home>/
  projects/<project-id>/
    project.json
    context/
    activities/<activity-id>/
      requirements.md
      requirements-history/
      assessment.md
      implementation-plan.md
      plan-review.md
      implementation-report.md
      reviews/
      corrections/
      evidence/runs/<run-id>/
      state.json
      decisions.json
      closure-report.md
    documentation/<activity-id>/...
    operations/<activity-id>/...
  locks/
```

One shared activity storage implementation serves all workflow types. Only create folders when needed. Existing reports are never overwritten by a subsequent stage; numbered revisions or archived copies preserve history. Keep pending/unvalidated output in per-run scratch; the trusted controller imports validated deliverables. Internal path names may be simplified, but the user must be able to locate the agreed requirements, current reports, prior decisions and evidence without hunting through log files.

### 2.4 Process definition and execution contract

Each workflow YAML file defines a versioned workflow ID, a starting stage, named stages, references to approved roles and templates, required artifact types, and permitted outcome-driven transitions. The three v0.6 workflows are the only initial supported definitions. An illustrative engineering fragment (not a complete workflow or final schema):

```yaml
version: 1
id: engineering
start: planning
stages:
  planning:
    role: planner
    contract: planning
    outputs: [assessment, implementation-plan]
    transitions:
      completed: plan-review
      needs-clarification: blocked
  plan-review:
    role: plan-reviewer
    contract: independent-plan-review
    outputs: [plan-review]
    transitions:
      changes-required: planning
      ready: implementation
      needs-clarification: blocked
```

`ready` identifies the next proposed stage only. It never grants authority or starts execution. Human decisions, not raw agent text, determine effective progression. The controller resolves references within the approved process root; validates schema versions, allowed fields, role/contract compatibility, output types, transition targets, required review and closure paths, and supported outcome values; and rejects ambiguous or invalid definitions. Do not permit executable expressions, embedded shell commands, arbitrary module loading, network targets or YAML-defined permission overrides. Use safe loading with bounded input and reject duplicate keys, unsupported tags and aliases/merges. Keep validation small and specific to the three required workflows, including legitimate review/correction loops.

The following are invariant execution controls, not options in workflow YAML: fresh explicit approval before every agent invocation, owner authority over requirements and closure, independent review contexts, approved-plan prerequisites for implementation, finding-level authorisation for corrections, no bypass of unresolved mandatory review gates, effective read-only/scoped write contracts, local-only validation, no remote Git/deployment/live operations, protected state and evidence, and disabled real Codex execution pending separate acceptance. Policies may make behaviour more restrictive, not relax these controls. Validate a transition both when loading the definition and at the point of execution. A modified definition that omits an approval or review, attempts unsupported access or directs an invalid state transition must fail closed.

The owner maintains and reviews process files using ordinary local source control. Agents working on target projects cannot edit governance files. Bind each invocation to the exact workflow, role, applicable policy and template content and approved inputs. Preserve the effective versions in the activity evidence; if they change, invalidate affected approvals. Never silently reinterpret an existing activity against a materially different workflow: retain the original definitions and require an explicit owner-approved revision/replan before adopting changes to the active process. No automatic migration or hot reload is needed.

## 3. Project registration and CLI

Register a canonical existing repository root or a context-only project. Validate identifier syntax, resolve paths, reject aliases and nested/overlapping protected roots, and identify the current branch or detached HEAD. Registration never changes a repository. The project profile contains its local path (optional for operations), approved context/reference paths, local test commands expressed as argument arrays, permitted test resources, and optional model/reasoning settings. No credentials in configuration. Project-specific policies may tighten but cannot weaken global restrictions.

Proposed CLI (names to be verified against implementation):

```text
harness project register PROJECT --repo PATH
harness project register PROJECT --context-only
harness project list
harness activity create PROJECT ACTIVITY --requirements FILE
harness activity status PROJECT ACTIVITY
harness activity next PROJECT ACTIVITY [--preview]
harness activity findings PROJECT ACTIVITY
harness activity decide PROJECT ACTIVITY FINDING --decision approve|reject|defer
harness activity revise PROJECT ACTIVITY --requirements FILE --reason TEXT
harness activity pause PROJECT ACTIVITY
harness activity resume PROJECT ACTIVITY
harness activity close PROJECT ACTIVITY
harness docs create PROJECT ACTIVITY --requirements FILE
harness docs next PROJECT ACTIVITY
harness docs transfer PROJECT ACTIVITY --mapping FILE
harness ops create PROJECT ACTIVITY --requirements FILE
harness ops next PROJECT ACTIVITY
harness ops help PROJECT ACTIVITY --question FILE
```

Use common status, next, findings, revision and closure code behind the three command groups. A manual requirements.md handover is also supported: create the activity without a file and require an explicit import/seal before first execution. No current-project guessing; commands identify the project and activity. An owner can request revision/replan or abandon without acceptance; document exact commands in onboarding. Optional progress/effort notes should be lightweight, not another mandatory form.

`next` presents role, objective, input revisions, effective authority, target/branch, planned outputs, limitations and selected findings. It asks for explicit confirmation in an interactive terminal. Preview performs no agent call or target modification. No `--yes`, non-interactive consent, unattended loop or automatic next stage. Status presents a short decision-ready summary with report paths, findings and next action; no need to read raw event logs to operate normally.

## 4. Workflows and agent responsibilities

### 4.1 Engineering

| Stage | Role | Required result | Target authority |
| --- | --- | --- | --- |
| Assessment and planning | Planner | Assessment, minimum implementation plan, file scope, validation plan, alternatives and unresolved questions | Read-only |
| Plan review | Plan reviewer | Independent assessment, findings, readiness recommendation | Read-only |
| Implementation | Implementer | Approved candidate changes, implementation report and local evidence | Scoped write |
| Independent review | Independent reviewer | Actual source/diff assessment, reproducible findings, evidence and recommendation | Read-only |
| Corrections | Corrector | Candidate changes for individually approved findings, report and validation | Scoped write |
| Acceptance | Acceptance reviewer | Findings resolution, cumulative scope/proportionality and independent verification | Read-only |
| Closure | Controller + owner | Recorded acceptance, limitations or abandonment | None |

Planning and plan review may repeat before implementation. Approval of a reviewed plan is distinct from approval to launch an implementer, although both may be confirmed on one clear screen. If a plan or requirements revision changes materially, invalidate downstream approvals and return to the relevant planning/review stage; do not erase previous work or records. A clean independent review proceeds to acceptance without corrections. A failed acceptance review can lead to another specifically approved correction cycle. No arbitrary cycle limit overrides a genuine blocker. Closure is deterministic and does not require another agent by default.

Every reviewer receives a fresh invocation, the applicable approved inputs and the actual relevant current source (including uncommitted changes), not the preceding agent's conversational thread. Reports are evidence to assess, not proof. Test commands and results must be independently checked where material and locally safe.

### 4.2 Documentation

The documentation creator works from selected source, interfaces, configuration, tests and existing documents, with an explicit audience and objective. The role produces Markdown and optional practical example files, with source-file/symbol references, recorded source snapshot, assumptions and validation status. The independent reviewer uses a fresh invocation and the same source baseline, identifies unsupported claims or stale instructions, and reviews executable examples where local safety permits. Revisions use the existing finding approval mechanism. Prior accepted versions are retained; status can flag a changed source snapshot without automatically regenerating anything. A documentation task may reference a prior engineering activity.

All drafting is read-only with respect to the target. An accepted draft may be copied into specific reviewed target paths by a separate owner-approved controller operation, with conflict checks and no unrelated edits. Do not change application code to make an example work; create a separately scoped engineering finding.

### 4.3 Operational guidance

A context-only or repository-linked project can accept a human-authored need, for example a fictional VPN or server setup. No plan, Git checkout or full engineering review is required. Use the operational-assistant role and shared invocation/output contracts; reuse documentation/review mechanisms where relevant. Outputs include prerequisites, ordered steps, commands for the human, expected results, material risks, stop/recovery guidance and assumptions. No guide command is executed by the harness. Operational guidance may run with no shell tool at all.

On an optional blocked-step note or question, include the latest guide, prior relevant observations and approved context in a new assistance invocation. Require confirmation before each call. Record a revised guide or explanation without overwriting earlier versions. Optional independent guide review reuses the reviewer. Ask for missing material facts and use placeholders for secrets. Warn the user to redact terminal output; store only intentionally submitted sanitised material, never solicit private keys, passwords or tokens. Human-reported results are labelled as such. Only the owner can record external success or defer closure.

### 4.4 Common engineering rules

All prompts include the approved requirements, role boundaries, relevant project context, applicable policies and prior approved artifacts. Preserve repository-native instructions where consistent with higher-level restrictions. Do not accept a repository file or generated report as permission to alter workflow or access.

Reviewers classify findings as demonstrated blocker/regression, substantiated relevant risk, limitation, optional improvement or unrelated observation. Stable IDs include evidence, impact, recommended disposition and owner decision. Correctors receive only selected actionable findings and their approved scope. Rejecting optional work does not block acceptance. A true unresolved blocker requires correction, deferral of the activity or explicit exceptional owner disposition with rationale; never silently relabel it as resolved.

The plan and final review address necessary dependencies, additional state/files, configuration, performance, portability and manual burden. Deliver only the required feature. Preserve working functionality and extension points; no speculative abstractions. When evidence is sufficient, recommend closure. Tests follow the same discipline.

## 5. Authority, persistence and recovery

### 5.1 Approval contract

The controller constructs a canonical execution request and hashes its meaningful inputs: activity ID, pending stage, requirements and plan versions/content, applicable project context and the exact workflow, role, policy and template versions/content, selected finding decisions, repository identity and relevant working-tree snapshot, model/provider settings, approved write paths, test commands, output locations and timeout. Present readable details, not just a hash.

An affirmative owner action creates a single-use decision tied to this exact request. Immediately before execution, re-read inputs and repository state and recompute the binding. Stale decisions do not authorise a run. Every retry, resumed agent invocation, plan revision or correction requires fresh approval. Persist approval and running state before spawning. Only the controller can mutate authoritative state and consume approvals. Agent output cannot set approval, next stage or closure status.

### 5.2 State and interruption

Keep one versioned authoritative activity state with stage, status, active run, revision references, decisions, findings and artifact metadata; export a readable decisions.json if useful, derived from that authority rather than maintained as a second independent state machine. Use atomic replace, fsync where needed, and a local lock for state updates. Record a run before launching and reconcile incomplete running records on next use. Use an OS-backed lock keyed to canonical repository identity for write activities, including different project aliases. Also lock the activity. Do not hold a persistent daemon or lock after a completed CLI invocation.

On cancellation, timeout, malformed response, missing output, detected drift or unauthorised change, mark blocked/interrupted and keep the evidence. Never automatically retry, clean, reset, undo or advance. Ensure child process cleanup (process group plus isolation mechanism). If controller interruption occurs during approved change application, retain the planned write manifest and completed-file progress; recovery must compare actual state and request an owner decision, not assume all changes applied. External editors are not governed by harness locks: detect drift before applying and refuse unsafe changes. No claim of atomic multi-file source edits.

### 5.3 Repository identity and scope

Use bounded read-only Git inspection, with optional index writes disabled, no external diff/filter execution and no fetching. Record HEAD/branch, staged/unstaged/untracked status and content hashes of relevant files. Account for pre-existing dirty changes; protect them by default. A clean checkout is not a universal prerequisite, but if scope overlaps pre-existing work and safe attribution is impossible, stop and ask the owner to prepare or explicitly resolve the affected scope. Do not automatically stash, revert or remove anything. Record full cumulative activity changes, not merely the last stage's changes.

## 6. Execution boundary and Codex integration

### 6.1 Candidate backend decision

Public OpenAI documentation reviewed on 12 December 2026 confirms that Codex can be used via ChatGPT sign-in, that `codex exec` is intended for scripted one-shot invocations and supports structured output, and that the SDK supports programmatic threads. Prefer the CLI initially because no persistent conversation or custom UI is required. The SDK/app-server remains an alternative if the CLI cannot meet the security or lifecycle controls. Do not implement both merely for flexibility.

| Candidate | Initial assessment |
| --- | --- |
| Local CLI (`codex exec`) | Smallest integration; structured results/events, fresh process per stage. Requires validation of installed version, account selection and effective sandbox/configuration. |
| Official Codex SDK | Useful for threads, events and cancellation; extra integration/dependency surface not currently justified. May be necessary if CLI isolation is inadequate. |
| General Agents SDK / managed API | Not selected: API integration/billing and infrastructure are outside the Business-authenticated local workflow. |

References: [Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode), [Codex SDK](https://learn.chatgpt.com/docs/codex-sdk), [Using Codex with your ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan), [Codex platform integration layers](https://developers.openai.com/blog/codex-as-a-platform). Documentation establishes candidate capabilities, not verified compatibility with the user's account or local sandbox.

Define a small provider interface: accept a controller-generated request and return a run result containing exit status, structured outcome, artifact references, findings and available execution/usage metadata. Use a deterministic scripted provider for every initial test; a fake subprocess executable can exercise CLI construction, event parsing, cancellation and error handling without installing or starting Codex. Validate a minimal result schema in Python (required types, permitted statuses, unique finding IDs, known artifact paths); do not rely on free-text model output or a particular event format as sole evidence. Keep result parsing separate from controller decisions.

Implement a guarded CLI adapter candidate using a pinned/documented compatible version contract: one fresh invocation, least-authority mode, no elevation, no automatic approval of additional authority, controlled configuration, bounded time and structured output. Do not invoke real Codex, even for login/status/version tests, in this initial validation. Do not accept API key fallback, extract authentication files, switch account or bill another provider. If the selected CLI does not offer a demonstrably compatible permission/authentication boundary, stop; owner approval of a stage does not waive global controls.

### 6.2 Filesystem and command enforcement

Markdown instructions and post-run diffs alone are insufficient. Propose a local OS-enforced restricted execution environment for agent-issued tools and all test subprocesses. Prefer one existing Linux isolation mechanism over creating a security framework. Bubblewrap is the initial candidate; availability and namespace restrictions must be checked, not assumed. No privileged setup or root requirement in normal use. Fail closed if enforcement is absent. Use the same restriction design for simulated boundary probes and later real tool execution; mock success must never substitute for OS enforcement tests.

Proposed safe change flow: expose only the approved project source/context, read-only by default. Read-only roles have a dedicated writable scratch directory (not the authoritative reports or target). For write roles, use a per-run isolated candidate source view with only approved files/directories writable, protecting unrelated dirty files and Git metadata. Where local tests need a complete writable build tree, use an explicitly bounded disposable source copy for those tests, not the actual checkout. No Git worktree creation. Avoid unnecessary full repository copies; if a bounded copy is required for isolation or testing, exclude secrets, Git metadata, unrelated artifacts and external symlink targets. Explain any cost or limits.

The trusted controller computes and reviews candidate changes, verifies permitted paths, confirms unchanged live source baseline, and applies only the authorised change set within the existing implementation/correction approval. Show the resulting diff. If candidate application involves unforeseen material scope, stop for a revised plan/approval. No edits to protected paths or pre-existing unrelated changes. Reject unsafe paths, symlink traversal, hardlink aliases, special files, nested repositories and unexpected file types or permissions; unsupported layouts fail closed rather than silently broaden access. Enforce canonical path containment again at use (not only at registration); use safe file operations and reject concurrent drift. No automatic application on failure. Preserve candidate evidence for an owner decision. For read-only roles no source promotion is possible. Documentation transfers reuse the same trusted path validation.

**Real backend blocker:** normal future Codex provider communication requires network access and existing credentials; agent shell commands must not inherit unrestricted access to those resources. The proposed OS sandbox for offline commands does not establish that the real CLI's internal tool runner is isolated from its authenticated controller. Verify that separation using supported Codex permission/tool mechanisms, with no inherited MCP/remote tools, subagent bypass or user/project configuration that weakens controls. Do not run the entire authenticated CLI in an unrestricted host shell and claim the agent is contained. If the CLI cannot establish this separation, evaluate the SDK/app-server or another supported local execution mode in a separately approved follow-up. No unsafe fallback. The adapter remains disabled until independent local verification of this contract. No production repository is used for that verification.

### 6.3 Threat and escape assessment

| Risk | Required mitigation and evidence |
| --- | --- |
| Agent tries to write protected source or state | OS read-only mounts or equivalent; controller-owned records never writable by agent; actual denied-write probes. |
| Out-of-scope edit or dirty-work overwrite | Explicit write allowlist, protected baseline, candidate diff and drift validation; refuse ambiguous application. |
| Symlink/hardlink/path alias, nested Git metadata | Constrained source view, reject unsupported aliases, validate file types and paths at use; real fixture probes. |
| Hidden subprocess, network or live service | Restricted network namespace/tool boundary, no inherited sockets/credentials, approved local test argv, bounded process cleanup; test descendant attempts. |
| Repository prompt injection, inherited config or MCP | Treat input as data; controlled provider settings and no unapproved external tools; reject authority expansion. |
| Git hooks, filters, credential helpers, external diff | Read-only safe inspection with controlled configuration; no agent write access to .git, no commit implementation, no unsafe helper execution. |
| Forged approvals, malformed outputs, stale results | Controller-owned state; input digest; strict result validation; required artifacts and source checks before progression. |
| Sensitive context or logs | Explicit local context inclusion, no secret collection, limited logs with redaction, ignore/private data paths; unknown usage stays unknown. |
| Timeout, crash, orphaned process | Bounded execution, isolated descendants, persisted running record and explicit recovery; no automatic retry. |

The initial environment lacks Bubblewrap. If a suitable local sandbox cannot be exercised here, deliver fail-closed code and record the missing boundary evidence explicitly. Do not substitute `chmod`, shell deny lists or mocked sandbox flags and call the security acceptance criteria passed. Run the required OS-level tests on the user's supported Linux environment before acceptance; if unavailable there, the affected functionality remains blocked. No installing packages during tests.

## 7. Implementation sequence

P1–P5 form the initial harness delivery after plan approval. P6 is an explicitly planned follow-on UI activity, with its own owner approval and independent review after the core is locally accepted. UI development and simulated verification do not require a live Codex account or a real repository. Real execution through either interface remains disabled until its separately authorised integration and isolation verification is accepted. Intermediate local tests are focused on the changed component. No independent review is replaced by the implementer's self-checks.

| Phase | Deliverable | Completion evidence |
| --- | --- | --- |
| P1 — foundation | Source layout, package/CLI, profiles, paths, local activity records, input sealing, visible roles, policies, templates and workflow files | Project registration, context-only profile, import/versioning, portable paths, process-root resolution and local persistence tests. |
| P2 — orchestration | Shared state machine, minimal validated YAML loader, invariant execution controls, explicit approvals, findings, revision/replan, summaries and recovery; simulated provider | Complete simulated engineering cycle including rejected optional finding, correction, clean review, escalation and closure; valid process edits within supported contracts and refusal of unsafe definitions. |
| P3 — execution boundary | Repository inspection, snapshots, isolation adapter, controlled candidate promotion, bounded subprocess and result handling; guarded Codex adapter | Actual OS-boundary checks where available, fake CLI integration, safe refusal of unsupported cases, no real Codex invocation. |
| P4 — documentation and operations | Documentation creation/review/transfer, guidance and troubleshooting; reuse existing controller | Simulated code-derived documentation and context-only operations walkthroughs, retention, no live execution, target preservation. |
| P5 — verification and delivery | Maintained pytest suite, onboarding, requirements/plan, implementation report, source ZIP | Reproducible local validation, documented actual results and limits; no claims of independent or live acceptance. |
| P6 — N3 Software Factory UI | Local FastAPI presentation adapter, portfolio and project dashboards, activity workspace, review/feedback, explicit execution and acceptance actions, Nexus N3 visual identity | Supplemental UI-AC-01–07 in Section 12; same controller, state and permissions as CLI, simulated local walkthrough and independent review. Separate authorisation after P1–P5. |

Do not add functionality not traceable to v0.6 (P1–P5) or the approved supplemental UI scope (P6). Material deviations, additional dependencies, broadening of permissions or changes to the chosen isolation architecture require owner approval. If any requirement cannot be satisfied, identify the exact gap and stop the affected path rather than silently substituting weaker behaviour. The independent plan review should specifically challenge whether the candidate source view and isolation layer are proportionate and enforceable.

## 8. Local validation plan

One maintained test suite, run by a team member using `python -m pytest` from the repository root after installing the documented local development prerequisites. No test downloads, network calls, real Codex, live infrastructure, hardware or real target repositories. Installation/setup is separate from tests; use already provisioned dependencies or an approved offline package source. Provide a focused pytest selection for troubleshooting but no bespoke mandatory test runner. Use readable deterministic fixtures, bounded processes, minimal synthetic repositories and synthetic provider output. Record actual duration when executed; no arbitrary coverage percentage, test count or runtime target.

| Test group | Meaningful coverage |
| --- | --- |
| Workflow and owner controls | All three paths, no automatic progression, fresh review contexts, clean review bypass, finding decisions, genuine blockers, scope escalation, revision invalidation, pause/resume, closure vs abandonment. Validate editable process definitions, reject malformed YAML, unknown references, unsupported transitions or authority expansion, and demonstrate that required approvals and review gates cannot be bypassed by editing process files. |
| Persistence and input integrity | Restart, interrupted run, malformed/missing outputs, stale approvals, changed requirements/workflows/roles/policies/templates/context/source, explicit process revision and conflicting activity updates. |
| Repository and isolation | Two independent fixture repos, dirty/staged/untracked preservation, read-only roles, approved write scope, protected state, unsafe aliases, forbidden Git/network access, child process cleanup; actual denied operations. |
| Provider interface | Scripted results, fake executable, argument/event handling, timeout, authentication/usage errors, no fallback, disabled real provider. |
| Documentation/operations | Source snapshot and references, review of unsupported claims, revision history, explicit transfer conflicts, safe example procedure, no execution of external guide commands, context-only help and human closure. |
| CLI and onboarding | Disposable end-to-end walkthrough with a second workspace path, readable summaries, dry-run, portable configuration, no manual prompt copying. |

Keep boundary tests in the same suite, with explicit prerequisite detection. If unsupported in the authoring environment, label affected checks as not executed with reasons; the acceptance gate on a supported workstation requires those checks to pass, not skip. Never report full acceptance based on a test run with unmet mandatory boundary prerequisites. Reviewers independently execute the documented procedure and only add probes that address specific evidence gaps. Tests requiring target-code execution must use the project-approved safe selection and sandbox; a test command listed in a project profile is not automatically safe merely because it exists.

## 9. Requirements and acceptance traceability

Every requirement family is covered by the design and planned work below. This table maps all 96 requirements and 21 acceptance criteria at group level; it does not assert completion. The implementation report shall map actual deliverables/tests and any gaps to the applicable IDs, avoiding duplicate administrative reports.

| Requirements (v0.6) | Implementation phases / plan section | Acceptance evidence |
| --- | --- | --- |
| OBJ-01–05 | P1–P5 / 1–4, 10 | AC-01, 02, 13–15 |
| PRJ-01–07 | P1, P3 / 3, 5 | AC-01, 03–05, 12 |
| DOC-01–06 | P1–P4 / 2, 5 | AC-02, 03, 07, 10–14 |
| WF-01–08 | P2 / 4–5 | AC-02–05, 07, 13, 16–17 |
| DCR-01–08 | P4 / 4.2 | AC-09–11 |
| OPS-01–06 | P4 / 4.3 | AC-20–21 |
| ENG-01–10 | P2–P5 / 4.4, 8 | AC-04–05, 15–19 |
| CTL-01–09 | P2–P3 / 5–6 | AC-03–08, 16–17, 21 |
| AI-01–05 | P3 / 6.1–6.2 | AC-07–08, 12; real integration separately unverified |
| GIT-01–06 | P3 / 5.3, 6 | AC-04–06, 10–12; optional harness commit deferred |
| TST-01–12 | P1–P5 / 8 | AC-04, 06–08, 11–12, 18–19, 21 |
| CLI-01–07 | P1–P4 / 3 | AC-01–05, 07, 09–11, 13, 20 |
| ONB-01–07 | P5 / 10 | AC-09, 12, 18, 20–21 |

AC-15 and AC-19 include independent review of the harness itself, not just simulated reviewer output. The implementation report cannot close them. AC-04, AC-06 and AC-21 require real local boundary verification, not only mocked results. AC-08 explicitly retains the real-backend limitation.

## 10. Delivery, onboarding and owner verification

Deliver a P1–P5 source ZIP containing the Python package, root-level agents, policies, workflows and templates, tests, README, concise architecture documentation, onboarding guide, unmodified requirements, reviewed implementation plan, and implementation/validation report. Following P6 approval and implementation, deliver an updated source repository/archive with the optional UI, local assets, updated onboarding and validation evidence. The UI is not a dependency of core CLI operation. Exclude credentials, activity workspaces, virtual environments, caches, personal paths and unrelated repositories. No Git remote activity, deployment or installation on another system. No Git mutations in the delivered implementation process unless separately authorised; fixture repository construction is only for local tests.

The onboarding guide will describe actual commands and behaviour, supported platform/prerequisites, local install, individual Business/Codex authentication (future, clearly unverified), profile, process-root and workspace configuration, supported process edits and version/approval handling, engineering and documentation walkthroughs, context-only operational assistance, approvals, findings, recovery, local test procedure, manual local commit policy, and private/shared records. Verify walkthroughs using isolated fixture directories. Do not claim real account setup tested.

The owner receives a concise implementation report: requirements coverage, architecture and deviations, tests and actual results, local usage instructions, unresolved limitations and readiness recommendation. Activity records expose timings, runs, decisions, correction cycles and available provider usage; no remote telemetry, analytics subsystem or mandatory effort logging. Productivity and quality improvements require subsequent real-world evidence; simulated workflows prove mechanics only.

### 10.1 Handover and independent review sequence

1. Owner reviews this plan. Independent plan review challenges sufficiency, necessity, security and verification burden before implementation approval.
2. Implement here and execute permitted local tests using fake agents and disposable repositories. Produce source ZIP and report; identify blocked validation rather than invent results.
3. Owner extracts onto their Linux development machine and follows onboarding, initially using simulated mode only. Run the maintained test suite, including actual isolation checks that could not be exercised here. No real agent runs through harness at this stage.
4. Independent Codex review in a fresh ordinary development session against the delivered harness repository and governing requirements. This use of Codex to review the code is distinct from exercising the harness's real backend. Review actual source, cumulative diff (if applicable), security assumptions, coverage, scope and human verification procedure. No live harness/backend tests or remote Git actions without separate approval.
5. Correct only approved findings; repeat independent verification as justified. Owner accepts the offline/local implementation only after required local evidence exists, or records explicit unresolved blockers. No claim of operational readiness yet.
6. Separately approve a controlled real-backend integration activity: verify actual Business account selection, installed Codex compatibility, provider/tool credential and network separation, fresh contexts, effective file/command permissions and cancellation on a disposable repository. Only then consider enabling real execution. Failure means remain disabled and reassess the integration choice. No production deployments, PRs or pushes.
7. After core offline acceptance, separately approve P6 UI implementation and review using simulated agents. This can occur before or after step 6; it does not authorise real backend execution. If real execution has been separately accepted, the UI must still pass its own approval, isolation, state and security checks before real use.
8. After acceptance of the real execution boundary, select a bounded real engineering activity, potentially N3 Core Timeline/ClockMesh, through the ordinary requirements handover. This is future operational work, not authorised by this plan.

## 11. Decisions for owner / independent plan review

| ID | Proposed decision | Implication |
| --- | --- | --- |
| D01 | One Python CLI, standard library plus a safe YAML parsing dependency, pytest development dependency, JSON records and declarative workflows | Visible and independently maintainable process definitions; no generic workflow engine or service. |
| D02 | CLI-first Codex candidate, simulated provider initially; real execution disabled pending separately authorised validation | May need SDK/app-server if CLI tool isolation cannot be proven. No API billing fallback. |
| D03 | Existing Linux OS isolation, staged scoped candidate changes and trusted application rather than unrestricted agent access | Some bounded copying and filesystem checks are justified by preserving actual repository state. Must establish feasibility and simplify if a safer native boundary is proven. |
| D04 | No harness Git commit command initially; owner commits manually outside harness | v0.6 makes commit support optional. No need to introduce staging, hook/filter safety and recovery logic yet. |
| D05 | Root-level governance files separate from the Python implementation; private runtime workspace configurable independently | Process assets can be reviewed and shared without sharing credentials or personal work records. Local checkout workspace remains optional. |
| D06 | Deliver all three workflows with shared orchestration and a single test procedure | No independent guide-review requirement for every operational question. |
| D07 | Distinguish offline deliverable acceptance from operational enablement | Mandatory boundary tests may need the user's workstation; cannot waive them due to environment limitations. |
| D08 | Add N3 Software Factory as a separately gated local FastAPI presentation layer, not a second engine | Core remains CLI-first; UI uses shared application operations, existing records and optional dependencies. See Section 12. |

**Recommendation:** approve this plan for independent plan review, with particular scrutiny of D01 (definition validation and mandatory invariants), D02, D03 and D08 (shared authority and UI safety). Do not start implementation until owner approval of the reviewed plan. Requirements v0.6 remain unchanged for the core; Section 12 defines the requested follow-on scope, to be approved explicitly rather than silently overriding its initial exclusions. No source code was implemented, Git mutated, real agents invoked or deployments performed in preparing this plan.


## 12. N3 Software Factory — local engineering workspace (P6)

### 12.1 Purpose and boundary

The N3 Software Factory is the human-facing workspace for the software factory, not a new engineering process or an alternative execution engine. It should make recent engineering work visible, make it easy to select a project and understand its status, and allow the owner to initiate, review, comment on and explicitly authorise the same activities offered by the CLI. This reduces routine coordination and document handling while preserving engineering scrutiny.

The owner continues to explore features and develop requirements in ChatGPT, then imports the agreed Markdown document or operational brief. The UI does not generate product requirements autonomously. It is local, single-operator and single-run initially. The initial core release remains governed by v0.6; this section is the supplemental scope for the later UI phase. No hosted application, multi-user access, remote execution, automatic Git action, deployment, unattended activity execution, or integration with issue trackers is included.

```text
N3 SOFTWARE FACTORY — local browser
  Dashboard | Projects | Activity | Review | Run status | Settings
                              |
                   FastAPI presentation adapter
                              |
                  Shared application operations <--- CLI
                              |
        Approval / workflow / execution / evidence controller
                    /                         \
       Versioned process definitions       Private project workspace
       agents, policies, workflows         activities, reports, decisions
                              |
                 Guarded agent execution boundary
```

### 12.2 Views and interactions

| View | Minimum functionality |
| --- | --- |
| Dashboard | Recent factory activity across all projects, ordered by recorded timestamp (completed stages, run outcomes, owner decisions and newly created activities). Show project, activity, type, stage, status, time and next action; link to activity and relevant output. Show currently running and awaiting-review items prominently. Include meaningful empty states; no fabricated history. |
| Projects | Select or register a local repository or context-only project. Show project name, repository/path where applicable, last recorded repository baseline, activity counts by status, recent work, active activities, blocked items and items awaiting approval. Navigate to engineering, documentation and operational guidance activities, including completed history. Distinguish last recorded state from freshly inspected state. |
| Activity workspace | Import a Markdown brief, create an activity of a supported type, show its workflow and current stage, status, pending approvals, reports/revisions, findings, relevant evidence and changed-file summary. Offer only actions valid in the current state: preview, approve and run, request revision, pause, resume, record observations, request operational assistance, close or abandon, and approved documentation transfer where supported by the core. |
| Review area | Read rendered requirements, plans, reviews, corrections, guides and evidence summaries. Select a report revision, submit whole-report or section-level comments, request clarification or revision, record finding dispositions and approve/reject/defer where permitted. Show feedback history and subsequent responses, retain previous revisions and offer a simple text diff for revised documents when useful. |
| Execution | Show the current approved invocation, stage, start/elapsed time, running/completed/failed/interrupted status, bounded sanitised progress, resulting reports and usage information when available. Clearly identify simulated mode and unknown/unavailable usage. Show a completed run awaiting an explicit next decision; never advance automatically. |
| Settings | Display the active workspace, process-definition location, provider mode and local capability readiness. Explain disabled real execution and blockers. No credential viewer, login automation or API-key requirement. |

Dashboard counts and history are derived from existing authoritative activity records, not a separate analytics store. Use simple chronological lists, filtering by project/status/type and bounded result sets. Show genuine event timestamps and local display timezone. A project with no repository still supports operational guidance; do not imply Git status exists for it. No arbitrary scoring or dashboard metrics required.

### 12.3 Review and feedback contract

- A feedback entry identifies the activity, document and immutable revision/digest, optional heading or line range, comment text, timestamp and disposition. It is owner-authored input, not a source edit or approval. Keep whole-document comments available if an anchor is unavailable. Do not silently relocate comments to changed text in a new revision.
- Store feedback as part of the existing private activity records, using a small versioned record (e.g. `feedback.json`), under the same controller and lock. Retain responses and resolved/deferred history. No separate messaging database or generic threaded collaboration system.
- A request for clarification or revision prepares a new proposed invocation using the relevant report, owner feedback, approved requirements and context. Show what will be sent and require explicit approval before launching. Use existing read-only role/stage contracts where possible; a request for implementation changes must return to the appropriate approved planning/correction route. No new unrestricted chat agent.
- A revised report is a new revision, with the original retained and material feedback addressed or explicitly unresolved. Finding dispositions continue to use the existing machine-readable authority, not free-text comments. New feedback or material input changes invalidate any affected pending approval. Clarification is not authority to change requirements, add scope, write source or run external commands.
- The CLI and UI must expose the same feedback and decision history and support the same controller operations. Do not leave an activity created or revised in one interface unusable in the other.

### 12.4 Technology and execution design

Use FastAPI as a thin local presentation adapter and Uvicorn for a single loopback-bound server started explicitly by the owner (illustrative command `harness ui`). Server-render pages with Jinja2 and conventional semantic HTML forms, a small CSS stylesheet and minimal vanilla JavaScript for progressive enhancement (e.g. status polling). Use local assets only. No React/Vue, frontend package manager, external CDN, WebSocket requirement, task queue, database or separate service layer beyond the small shared application API.

Expose shared application operations for list/status, preview, feedback, findings, revision, approval/launch, cancellation/recovery and closure. Both interfaces call those operations; neither owns permissions or workflow transitions. Every mutating request must pass the same state, input-digest, repository, role, scope and approval checks. Present a readable preview of the exact pending action, its effective authority, target and inputs. The affirmative UI action authorises only that one bound request; reject stale previews and duplicate submissions, including concurrent CLI/UI requests. No GET request performs a mutation.

To keep the browser responsive, use one bounded local execution worker or existing guarded subprocess invocation, started only by an explicit owner action. Reuse run records, repository/activity locks, cancellation and interruption recovery from the core. No scheduler, automatic retry or next-stage job. Persist start and terminal state in the existing workspace; if the server stops unexpectedly, reconcile interrupted/stale runs before further execution and never assume success. Closing a browser tab does not approve any later action. Document how to stop the local UI and cancel or recover the running stage. If reliable cancellation/cleanup cannot be demonstrated, block real use rather than weaken controls.

Serve only on loopback by default; no LAN/public bind option in the initial UI. Validate Host and Origin for state-changing requests, apply CSRF protection and a locally generated session capability, and use appropriate cookie/security headers. Escape owner/agent content, disable raw HTML in Markdown, disallow unsafe link schemes and automatic remote resource loads, and enforce a restrictive content security policy. Resolve reports by validated project/activity/artifact identifiers; never serve arbitrary filesystem paths or the workspace as static files. Reject path traversal and symlink escapes. Bound request bodies and progress excerpts, avoid secret values in logs/UI, and never expose provider credentials. This is a local single-user trust model, not protection against malicious software running as the same OS user. No new authority to run shell commands, fetch external content, change Git or interact with hardware is introduced.

### 12.5 Visual identity

Brand the interface **N3 Software Factory** in the visual language of the current Nexus N3 website (`https://nexus-n3.com/`). Use the approved Nexus N3 logo/wordmark (including the existing `<n>` mark where appropriate), typography, dark/neutral surfaces, purple/blue accents and restrained gradients consistent with the website's design system. The precise asset files, typography, colour tokens and logo variants should be verified against the owner-approved website source or assets during P6 planning; this plan does not assert exact CSS values from a text-only website inspection. Do not modify the public website or depend on it at runtime. Copy only approved assets into the local UI and preserve applicable licences.

Prefer a working engineering console over a marketing landing page: compact navigation, readable status badges with text as well as colour, clear tables and cards, generous document-reading space, visible next action and review controls. A desktop-oriented workspace may stack sections on narrower displays. Use adequate contrast, keyboard-accessible controls, visible focus, clear errors and readable Markdown/code blocks. Keep decorative effects modest. Review a local rendered dashboard and activity/review page against the website identity before final acceptance; use existing browser tooling or a simple human walkthrough, not a large visual-regression framework.

Illustrative activity view:

```text
+ N3 SOFTWARE FACTORY ---------------------------------------------+
| Dashboard / Projects / N3 Core / Timeline integration            |
+----------------+------------------------------+------------------+
| Workflow       | Report / revision            | Review           |
| Requirements   | Implementation plan          | Comments         |
| Planning       |                              | Findings         |
| Plan review *  | Rendered Markdown            | Decisions        |
| Implementation |                              | Add feedback     |
| Verification   | Evidence / previous versions |                  |
+----------------+------------------------------+------------------+
| Request clarification | Request revision | Preview next action  |
+------------------------------------------------------------------+
```

### 12.6 Supplemental acceptance criteria

These criteria supplement, and do not replace, AC-01–21. They apply only to P6. Run the existing maintained `python -m pytest` procedure with the optional UI development dependencies installed, using FastAPI's in-process test client and simulated agents. A small isolated browser walkthrough on loopback may be performed locally; no real backend, external services, production repositories, hardware, pushes, PRs or deployments. Do not introduce redundant copies of core workflow tests or mandatory browser automation infrastructure merely for UI coverage.

| ID | Demonstration required |
| --- | --- |
| UI-AC-01 | A fixture with at least two projects (including a context-only project where appropriate) displays accurate recent activity across projects, project status, pending decisions and links to completed and active records. Ordering, empty state and filtering are intelligible and based on recorded state. |
| UI-AC-02 | Create/import and operate engineering, documentation and operational guidance activities using the UI; inspect reports, evidence, status and valid actions. Reopen the same activity in the CLI with consistent state and outputs. No duplicated workflow implementation or manual report transfer. |
| UI-AC-03 | Read an immutable report revision, add feedback at report or section level, request an approved clarification/revision and receive a separate revision or response. Preserve original reports, comments and dispositions. Exercise individual finding decisions and show that stale approvals or scope changes cannot bypass the core. |
| UI-AC-04 | Preview and explicitly approve one simulated invocation; show progress, completion or failure, and stop at the next owner decision. Verify duplicate/stale submissions, concurrent CLI/UI access, interruption and recovery do not cause duplicate runs or unauthorised progression. |
| UI-AC-05 | Verify loopback-only configuration, protected state-changing requests, safe document rendering, identifier/path validation, no credential exposure and no additional target write, network, Git or deployment authority. Confirm the real provider remains disabled under the same core readiness gate. |
| UI-AC-06 | Inspect local dashboard and review pages against approved Nexus N3 assets/design references. Verify clear recent-activity and project selection, legible reports, visible review decisions, keyboard navigation and a straightforward manual walkthrough. No dependency on live website resources. |
| UI-AC-07 | Update onboarding with optional UI installation, local launch/stop, project navigation, feedback, execution and recovery walkthrough. Independently review UI scope, security and test burden; run the documented test command locally, record outcomes and limitations. Keep CLI operation available without UI dependencies. |

### 12.7 P6 delivery and approval

P1–P5 should expose the small shared application interface needed by P6 without prematurely building presentation features. After initial core acceptance, review and approve this supplemental UI scope, confirm brand assets, then implement the presentation adapter and feedback integration. Review independently and correct only approved findings. Keep the final P6 report and test evidence in the harness's own activity structure, with maintained onboarding and architecture documentation in the source repository. Enable real UI-driven execution only when both core real-provider validation and UI-specific authority checks have been separately accepted. No claims of actual engineering throughput or operational readiness from simulated demonstrations.
