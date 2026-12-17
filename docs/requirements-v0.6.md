# Engineering Harness — Requirements Specification

| Field | Value |
| --- | --- |
| Version | 0.6 |
| Date | 12 December 2026 |
| Status | Draft for owner review; implementation not authorised |
| Product | Standalone engineering harness |
| Initial target environment | Local Linux development workstation |
| Initial interface | Command-line interface (CLI) |

**Revision 0.6:** Adds operational guidance and interactive troubleshooting for human-executed activities, including external infrastructure and hardware setup. Supports activities without a target repository, retains project context and guidance history, and reuses the existing documentation, approval and execution mechanisms. External commands and live verification remain human responsibilities; the harness performs no external operations. All previous requirements and restrictions remain in force.

**Revision 0.5:** Establishes proportionate, comprehensive and human-executable local testing across projects. Requires a simple maintained validation entry point, risk-based coverage, reuse of existing tests, justified test infrastructure and independent reproducibility. Avoids duplication, excessive repetition and avoidable manual setup without weakening safety controls or regression coverage. All previous requirements and restrictions remain in force.

**Revision 0.4:** Strengthens scope discipline and prevention of over-engineering across planning, implementation, review, correction and closure. Requires the minimum sufficient change, traceability to approved requirements, separation of unrelated observations from acceptance blockers, and an explicit stopping condition. Reuses existing reports and approval gates rather than introducing a separate governance process. All previous requirements and restrictions remain in force.

**Revision 0.3:** Establishes the dual purpose of the harness as a competent, process-bounded software engineering capability and a human-led software factory. Adds explicit objectives, operational effectiveness requirements and acceptance evidence for reducing engineering coordination effort while maintaining quality and human control. All existing restrictions and documentation/onboarding requirements remain in force.

**Revision 0.2:** Adds a repository-grounded documentation creation workflow and a maintained team onboarding guide. All existing local-only validation, approval, Git and deployment restrictions remain in force.

## 1. Background and purpose

The existing engineering workflow uses ChatGPT to explore features, discuss requirements and architectural alternatives, and prepare requirements documents. Codex is then used to assess the codebase, develop implementation plans, implement approved changes, independently review the work, correct findings and establish readiness for closure. The approach is effective but requires manual preparation of prompts, transfer of reports and coordination of each stage.

The engineering harness shall automate that coordination while retaining human authority over engineering decisions. It shall be a standalone tool usable across repositories, including N3 Core, plugin repositories, supporting libraries and unrelated projects. It shall not become a dependency of any target application's runtime.

### 1.1 Purpose

The Engineering Harness is intended to provide a competent, controlled software engineering capability through the coordinated use of specialist AI agents operating within an established engineering and assurance process.

It acts as a software factory, enabling the organisation to delegate software investigation, implementation planning, development, review, correction, verification and technical documentation while retaining human authority over requirements, architectural decisions, scope and acceptance.

The objective is to increase engineering capacity and development throughput without a corresponding increase in manual engineering effort, operational complexity or technical risk.

By reducing the effort required to coordinate and execute software engineering activities, the harness enables the organisation to dedicate greater attention to business development, customer engagement, product strategy, hardware and system development, integration and real-world validation.

The harness is not intended to replace engineering judgement or operate without oversight. It is intended to execute engineering work competently, consistently and transparently within defined boundaries, producing the evidence required for informed human decision-making.

**Guiding principle: automate engineering coordination, not engineering authority.**

**Engineering principle: deliver what is required, not everything that could be improved.** Prefer the minimum sufficient, maintainable change that meets the agreed requirements and preserves existing behaviour outside the authorised scope. Design for change by respecting existing extension points, not by implementing speculative future capabilities. A competent engineer knows when not to change something and when to stop.

### 1.2 Intended operating model

The organisation retains ownership of business and product direction, feature exploration, requirements and material design decisions. Agreed requirements are handed to the harness. The harness performs authorised software engineering work, including local software verification and technical documentation, with human approval before each agent invocation and final human acceptance. Hardware development, system integration, field testing and commercial delivery remain human-led activities outside the initial harness execution scope. The harness may support these activities by producing operational guidance and helping interpret human-supplied observations; it shall not perform the external work.

The specialist roles collectively provide the capabilities of a competent engineer: understand the problem, investigate existing code and constraints, challenge assumptions, select proportionate solutions, preserve compatibility, implement maintainable changes, establish evidence, document limitations and escalate material uncertainty. The system should reduce routine prompting, report transfer and coordination, not reduce necessary engineering scrutiny.

### 1.3 Organisational outcomes and measures of effectiveness

Success is measured by useful accepted engineering outcomes, not lines of code, number of agents or volume of reports. The intended improvements are reduced human coordination time and routine engineering effort, greater development capacity, sustained or improved engineering quality, controlled usage and maintenance costs, useful documentation, and more time available for business and physical system development.

| Measure | Intended outcome | Practical evidence |
| --- | --- | --- |
| Human coordination effort | Reduced | Owner interventions, approval steps, manual prompt preparation and report transfers; optional owner-recorded effort |
| Engineering throughput | Increased | Accepted activities and elapsed time by stage, interpreted against activity scope and complexity |
| Engineering quality and regression risk | Maintained or improved | Independent findings, correction cycles, acceptance evidence and subsequently observed regressions where available |
| Proportionality and operational complexity | Controlled | Review of new dependencies, state, configuration, maintenance obligations and manual steps |
| Documentation quality | Improved | Codebase-grounded documentation, independent review and locally verified examples or explicit limitations |
| Agent usage and engineering cost | Controlled | Available execution and usage records, with unavailable data identified rather than estimated as fact |
| Capacity for other organisational work | Increased | Optional owner assessment of time freed for business, hardware, integration and validation activities |

Initial simulated tests can demonstrate the workflow and its reduction of manual handoffs, but cannot establish real engineering competence, productivity gains or commercial return. Those outcomes shall be assessed later through owner-authorised real engineering activities, using comparable historical or manually coordinated work where available. No fixed numerical productivity target is imposed before an evidence baseline exists.

| ID | Requirement |
| --- | --- |
| OBJ-01 | Provide a reusable, process-bounded software engineering capability across registered repositories, covering investigation, planning, implementation, independent review, corrections, local software verification and technical documentation. Do not autonomously choose product priorities or expand approved scope. |
| OBJ-02 | Reduce routine human coordination by constructing role-specific instructions from approved inputs, locating relevant context, collecting outputs, maintaining activity state and preparing the next proposed action. The owner shall not need to recreate prompts or manually transfer reports between normal stages. All existing approval gates remain mandatory. |
| OBJ-03 | Present concise, decision-ready stage summaries identifying results, evidence, changes, limitations, findings requiring decisions and the next proposed action, with access to full reports. Do not require the owner to reconstruct the engineering history from execution logs. |
| OBJ-04 | Make effectiveness assessable using existing local workflow records, including stage duration, agent invocations, correction cycles, approval decisions and reported usage where available. Permit optional owner-recorded effort or observations without requiring additional routine manual data entry. Clearly distinguish simulated evidence from actual operational results. No remote telemetry or additional analytics infrastructure is required. |
| OBJ-05 | Keep the harness itself proportionate to its purpose: prefer simple, maintainable mechanisms, reusable across projects and team members, and avoid features that introduce unnecessary ongoing administration or engineering effort. The plan and independent plan review shall explicitly consider the cost and complexity of operating and maintaining the harness. |

## 2. Scope and responsibilities

### 2.1 ChatGPT and human owner

Feature exploration, business and product direction, requirements development, conceptual architecture, and discussion of significant design decisions remain outside the harness. The human owner supplies an agreed Markdown requirements document and any relevant supporting material, reviews agent outputs, authorises each agent execution, approves or rejects proposed changes and findings, and decides whether to accept the completed work.

The requirements document is the handover boundary. If the harness identifies a material ambiguity or requirement change, the activity pauses for owner resolution. The owner may discuss it in ChatGPT and supply a revised document. The harness must not substitute an agent's decision for that process.

### 2.2 Harness

The harness manages project registration, engineering activities, agent roles and instructions, repository assessment, implementation planning, review, implementation, correction, acceptance evidence, and activity closure. It stores its own process documentation, execution records and approvals by default. It also supports owner-requested creation and maintenance of codebase-derived tutorials, examples and guides through a separate documentation workflow. It also supports human-led operational activities through guide creation and contextual troubleshooting, including activities with no target codebase. It does not own business strategy or independently select product priorities.

### 2.3 Initial exclusions

The first release excludes web interfaces, hosted services, databases, autonomous scheduling, unattended multi-agent loops, remote execution, cloud agents, Jira/GitHub/Confluence integrations, automatic requirements generation, automatic repository provisioning, pull requests, pushing, merging, deployment and live testing. These may be assessed separately after the local workflow is proven. The initial workflow is sequential; parallel specialist reviews and simultaneous activities on the same working tree are not required.

## 3. Project and activity management

Operational guidance activities may use an existing project profile, or a context-only project with no registered repository. Repository-specific requirements (including Git identity, working-tree snapshots and source access) apply only when an activity explicitly uses a repository. Other approval, evidence, local-only and security controls continue to apply.

| ID | Requirement |
| --- | --- |
| PRJ-01 | Register multiple existing local repositories using a unique project identifier, canonical repository path and project-specific configuration. The harness shall not assume a particular language, framework, repository layout or test framework. |
| PRJ-02 | Maintain reusable, project-specific context, including architecture principles, constraints, validation commands, relevant references and optional approved product direction. The complete business plan is not required in the harness. |
| PRJ-03 | Create uniquely identified engineering activities within the selected project, each with a human-supplied requirements document. Requirements may be placed manually or imported from a local file. |
| PRJ-04 | Validate the selected repository, working tree, branch (or explicit detached state), requirements and project configuration before starting an activity. The owner selects/prepares the branch outside the harness. |
| PRJ-05 | Preserve the original requirements document. Changes must be supplied by the owner as new revisions, with provenance and a recorded reason. Affected approvals must be invalidated and the workflow returned to an appropriate earlier stage. |
| PRJ-06 | Preserve existing repository-native instructions, architecture documents and conventions. The harness must not create or alter target-repository AGENTS.md or other governance files unless the approved requirements explicitly call for it. |
| PRJ-07 | Prevent concurrent write activities against the same canonical working tree. Project registration and activity creation must not modify the target repository. |

## 4. Documentation and storage

The following structure is illustrative; the implementation planner may propose a simpler equivalent that meets the ownership and traceability requirements.

```text
engineering-harness/
  AGENTS.md
  README.md
  docs/
    onboarding.md                  # Maintained harness team onboarding guide
  agents/                         # Reusable role instructions (.md)
  policies/                       # Engineering, review, validation, approval
  workflows/                      # Versioned workflow definitions
  templates/                      # Report and requirements templates
  projects/
    <project-id>/
      project.yaml
      context/                    # Persistent project knowledge
      activities/
        <activity-id>/
          requirements.md         # Owner-supplied handover
          requirements-history/    # Previous revisions, if any
          assessment.md
          implementation-plan.md
          plan-review.md
          implementation-report.md
          reviews/
          corrections/
          evidence/
          decisions.json
          state.json
          closure-report.md
      documentation/               # Documentation activity outputs (illustrative)
      operations/                  # Human-executed operational guides and assistance (illustrative)
  src/
  tests/
```

| ID | Requirement |
| --- | --- |
| DOC-01 | Store engineering plans, reviews, corrections, closure records, evidence and logs inside the harness project/activity structure by default. A target repository shall not receive these files merely because an agent worked on it. |
| DOC-02 | Keep source code and maintained regression tests in the target repository where the approved activity requires changes. Draft product/user/developer documentation in the harness by default; transfer or update genuine product documentation in the target repository only where the owner explicitly approves its destination and scope. Copying an engineering report to a target repository is an explicit exception. |
| DOC-03 | Retain approved inputs and prior outputs. A new review or correction must produce a separate record rather than overwrite an earlier report. Amendments must be traceable. |
| DOC-04 | Use human-readable Markdown for substantive reports and a minimal machine-readable format for state, approval decisions and findings. An agent's narrative shall not be the sole authority for workflow state. |
| DOC-05 | Record per-stage inputs, role and policy versions, repository baseline, commands/results, outcome, limitations and resulting artifacts. Preserve enough evidence to reproduce the engineering assessment without retaining unnecessary sensitive data. |
| DOC-06 | Keep credentials, authentication tokens, secrets, customer data and generated private work records out of committed harness source by default. Provide appropriate local ignore rules and configurable storage locations. Do not copy entire repositories or full business documents unnecessarily. |

## 5. Agent roles and engineering workflow

The workflow shall use distinct agent invocations with explicit role instructions, inputs, outputs and effective permissions. These are roles, not necessarily different models. An independent review requires a fresh context and independent verification; it must not rely on implementation-agent conversation history or self-attestation.

| Stage | Role | Required outputs | Target-repository authority |
| --- | --- | --- | --- |
| 1 | Planner | Codebase assessment, minimum sufficient implementation plan, alternatives considered, proposed tests, risks, questions and non-goals | Read-only |
| 2 | Plan reviewer | Independent plan assessment, challenge to necessity and scope, findings, recommended changes and readiness recommendation | Read-only |
| 3 | Implementer | Approved code/test/documentation changes, implementation report, local validation evidence | Scoped write |
| 4 | Independent reviewer | Findings, evidence, regression and scope assessment, separated out-of-scope observations and readiness recommendation | Read-only |
| 5 | Corrector | Changes limited to approved findings, corrections report and local validation evidence | Scoped write |
| 6 | Acceptance reviewer | Findings resolution matrix, independent validation, cumulative proportionality assessment and acceptance recommendation | Read-only |
| 7 | Closure | Recorded owner decision and closure report, with accepted limitations and remaining work | No source changes |

Read-only roles may produce reports and temporary local test probes in explicitly designated harness/scratch locations. They must not alter target source, maintained tests, existing documentation or Git metadata. Tests requiring writable temporary files must use an appropriate disposable environment or designated scratch location, without weakening target access restrictions.

```text
Owner-supplied requirements
  -> [approve] Planner
  -> [approve] Plan reviewer
  -> [approve reviewed plan] Implementer
  -> [approve] Independent reviewer
  -> [approve specific findings] Corrector (if required)
  -> [approve] Acceptance reviewer
  -> repeat correction/review if authorised, or request owner acceptance
  -> owner acceptance -> Closure
```

| ID | Requirement |
| --- | --- |
| WF-01 | Require explicit owner approval before every agent invocation, including planning, plan revision, read-only reviews, correction cycles and any agent-assisted closure report. No stage may launch automatically on completion of a previous stage. |
| WF-02 | Allow the owner to approve, reject, request revisions, pause, abandon or return an activity for requirements clarification. Rejected or blocked stages must not silently progress. |
| WF-03 | Implementation may begin only with an explicitly approved requirements revision and implementation plan after independent plan review. Plan review findings requiring action must be resolved or explicitly dispositioned by the owner. |
| WF-04 | Corrections require owner selection of individual findings and approval of the correction scope. Unapproved recommendations, new issues and unrelated improvements must not be implemented. |
| WF-05 | Support repeated review/correction cycles. A clean independent review may proceed to acceptance without a redundant correction stage, with owner approval. Do not assume that any fixed number of review cycles establishes correctness. |
| WF-06 | Distinguish demonstrated defects, regressions, risks, limitations, suggestions and out-of-scope observations. Each actionable finding shall have a stable ID, supporting evidence, impact, proposed disposition and recorded owner decision. |
| WF-07 | A final reviewer may recommend acceptance, further corrections or deferral. Only the owner may accept remaining limitations and close the activity. Unresolved blockers prevent normal closure unless the owner explicitly records an exceptional disposition and rationale; abandonment must remain distinct from acceptance. |
| WF-08 | Preserve the ability to question earlier decisions, including the necessity and proportionality of already implemented corrections. A revised scope requires approval; an agent must not undo existing work unilaterally. |

### 5.1 Documentation creation and maintenance workflow

The harness shall include a dedicated Documentation Creator role and a reusable documentation workflow, available independently of feature or maintenance activities. A documentation task may also be linked to an engineering activity, including after closure. It must not be an automatic prerequisite for every engineering activity. Its purpose is to explain actual implemented software, rather than invent capabilities from product direction or requirements alone.

```text
Owner specifies documentation need, audience and scope
  -> [approve] Documentation Creator (read-only target access)
  -> draft tutorials, examples, guides and source/evidence references
  -> [approve] Independent documentation reviewer (fresh context)
  -> owner reviews findings and requests revisions if needed
  -> [approve] Documentation Creator (approved revisions only)
  -> [approve] Independent documentation reviewer (if revisions required)
  -> owner accepts local documentation outputs
  -> optional separately approved transfer to target repository
```

The existing independent reviewer role may be specialised for documentation rather than introducing an additional permanent agent role. Every invocation remains subject to Section 7; ordinary documentation acceptance does not authorise code changes, Git commits or publication.

| ID | Requirement |
| --- | --- |
| DCR-01 | Provide a dedicated Documentation Creator role capable of creating or updating tutorials, practical examples, getting-started guides, usage guides, configuration guides and developer/integration guides for any registered project. The owner selects the documentation type, intended audience, scope and output destination. |
| DCR-02 | Derive documentation from the actual selected local codebase, including relevant implementations, public interfaces, configuration, maintained tests and existing documentation. Requirements and proposed capabilities may provide context but shall not be represented as implemented features without evidence. |
| DCR-03 | Record the source repository, branch, commit and relevant working-tree snapshot, with source-file and symbol references sufficient to verify commands, interfaces, defaults and examples. Identify assumptions, unsupported environments, known limitations and any unverified claims. |
| DCR-04 | Use read-only target access when investigating and authoring documentation. Drafts, example files, review reports and validation evidence shall be maintained within the harness project structure by default. Do not modify application source or maintained tests to make a documentation example work; report any required code change as a separate engineering finding. |
| DCR-05 | Support standalone documentation creation and maintenance activities and links to existing engineering activities. Retain prior accepted versions, identify changed or potentially stale documentation against a newer source snapshot and permit owner-requested refreshes. Do not trigger automatic agent runs or regeneration. |
| DCR-06 | Where examples are executable, provide prerequisites, commands, expected behaviour and a reproducible local procedure. Validate only through approved local software tests, static checks or isolated fixtures; no live services, hardware, real Codex calls during harness validation, external downloads or deployments. Clearly label examples not executed and explain why. |
| DCR-07 | Independently review documentation against the selected code snapshot, checking correctness, completeness for the intended audience, example behaviour, unsupported claims and preservation of existing documentation. Reviewers must have a fresh context and read-only target access. Findings and revisions follow the existing approval process. |
| DCR-08 | Transfer accepted documentation or examples into a target repository only as a separate owner-approved local operation with explicit paths, conflict/overwrite checks and reviewed file contents. Preserve existing unrelated files. No automatic staging, commit, push, PR, external publication or deployment. |

### 5.2 Operational guidance and troubleshooting workflow

The harness shall also support operational engineering activities where the intended outcome is achieved by a human outside the harness, rather than by changes to a target codebase. Examples include preparing a WireGuard connectivity setup, configuring a Raspberry Pi, preparing a development server, or integrating instrumentation. A codebase may be relevant context but is not a prerequisite. This workflow is guidance and assistance, not infrastructure automation, remote administration or live system validation.

```text
Owner specifies the need, target environment, constraints and intended outcome
  -> [approve] Guidance creation (read-only context; local output only)
  -> guide with prerequisites, steps, checks and limitations
  -> owner reviews guide and manually performs applicable steps
  -> if blocked: owner supplies question, step and sanitised observations
  -> [approve] Contextual assistance (read-only context; local output only)
  -> explanation, diagnostic guidance or traceable guide revision
  -> repeat human execution / assistance as needed
  -> owner records observed outcome and closes or defers activity
```

Reuse the Documentation Creator and existing agent invocation, state and approval mechanisms where suitable. The planner may propose a lightweight guidance role or mode, but a separate engine, mandatory code review cycle, remote session manager, terminal automation or complex per-command tracking is not required. Independent guide review may be requested by the owner where justified by the risk or complexity. The human reviews guidance before acting and retains responsibility for external authorisation, execution and validation.

| ID | Requirement |
| --- | --- |
| OPS-01 | Support standalone operational guidance activities initiated from a human-supplied need or Markdown brief, optionally linked to a registered software project or engineering activity. Support context-only projects without a repository; do not require a Git checkout, code changes or implementation plan for a guidance-only task. |
| OPS-02 | Generate a practical, proportionate guide using the approved objective, supplied environment details, available local project context and relevant local references. Include prerequisites, ordered steps, commands or configuration examples where appropriate, expected observations, verification steps, significant risks, stop conditions and recovery/rollback guidance where applicable. Distinguish assumptions, version-specific information and unverified instructions. Ask for missing material facts rather than inventing configuration or claiming live verification. Use placeholders for sensitive or unknown values. |
| OPS-03 | Maintain the original brief, guide revisions, owner-supplied observations, questions, assistance outputs and closure decision in the harness activity structure. Support pausing and resuming without requiring the owner to restate all earlier context. Provide a simple optional way to record progress or the blocked step; do not require the owner to log every command or complete unnecessary checklists. |
| OPS-04 | Allow the owner to request clarification, troubleshooting or revised guidance at any point, supplying relevant redacted terminal output, error messages or observations. On explicit approval, use the existing activity context to explain the issue, distinguish demonstrated facts from hypotheses, propose focused diagnostic steps and update guidance when warranted. Material changes to the intended outcome or constraints require owner approval. Do not autonomously execute diagnostics or repeat agent runs. |
| OPS-05 | Guidance agents may read only explicitly authorised local context and write only designated harness/scratch outputs. The harness shall not execute external guide commands, access remote systems, modify network/firewall/host configuration, install software on external systems, access live hardware, use privileged commands on the operator workstation or perform live verification. Commands described in a guide are instructions for a separately authorised human, not executable harness actions. The existing local-only validation, Git, deployment and real-backend restrictions remain in force. |
| OPS-06 | Protect operational context and evidence: do not request, store or expose private keys, passwords, tokens or other secrets; instruct the owner to redact sensitive terminal output and configuration before submission. Clearly label unverified guidance and distinguish human-reported execution/observations from agent-verified local evidence. Only the owner may confirm the external outcome or accept limitations and close the activity; generating a guide or resolving a question does not establish operational success. |

## 6. Engineering and assurance policy

Scope discipline applies equally to all agents, including reviewers and correctors. The approved requirements define the intended outcome and boundaries; an implementation plan cannot silently broaden them. A review is an assurance activity, not an unrestricted codebase improvement exercise. Existing defects outside the activity may be reported for a future decision, but are not automatically acceptance blockers. A material issue that genuinely prevents safe or correct delivery must be escalated rather than ignored or fixed without authority.

Use the existing plan, reports, findings and approvals to demonstrate necessity and scope compliance. No additional mandatory report, agent role or approval stage is required for this policy.

| ID | Requirement |
| --- | --- |
| ENG-01 | Agents shall follow the approved scope, existing architecture, applicable project instructions and documented interfaces. Avoid opportunistic refactoring, speculative features and unrelated changes. Escalate conflicts instead of silently choosing which requirement to ignore. |
| ENG-02 | Assess proportionality against a demonstrated or clearly substantiated problem. Prefer the simplest effective solution and consider retaining existing behaviour when the evidence does not justify a change. |
| ENG-03 | Explicitly identify proposed new dependencies, persistent files or state, configuration, interfaces, schemas, resource costs, portability constraints, operational steps and manual interventions. Material additions require explicit approval before implementation; unanticipated additions must trigger a pause. |
| ENG-04 | Review changes against actual source, including staged, unstaged and untracked changes relevant to the activity, not only against HEAD or agent-authored reports. Independently validate the relevant behaviours, test adequacy and compatibility. |
| ENG-05 | Reports must distinguish observed evidence from inference, historical results from newly executed tests, and verified outcomes from untested claims. A passing test count alone does not establish acceptance. |
| ENG-06 | Acceptance shall assess the cumulative change set, including original functionality, performance/resource implications where relevant, operational complexity and all previously approved findings. Do not claim cross-platform, hardware or production compatibility without corresponding evidence. |
| ENG-07 | The planner shall propose the minimum sufficient implementation, considering reuse of existing components, a focused correction or retaining existing behaviour where appropriate. Avoid speculative abstractions, generalisation for hypothetical use cases, replacement of working components and unrelated cleanup. Explain material changes against an approved requirement, acceptance criterion or necessary regression protection, using the existing plan and reports. The plan reviewer shall challenge any change without a clear justification. |
| ENG-08 | Implementers and correctors shall limit the cumulative change set to the approved plan and selected findings. Necessary incidental changes (including tests and documentation) shall be justified by their contribution to the approved outcome. If an unforeseen material change or expansion of scope is necessary, pause and seek owner approval of revised scope before proceeding. Do not treat broad repository write access as authorisation to change unrelated functionality. |
| ENG-09 | Reviewers shall prioritise demonstrated failures against approved requirements, regressions caused or exposed by the change that materially affect the intended outcome, and substantiated risks relevant to safe and correct delivery. Separate optional improvements, pre-existing unrelated defects, style preferences and speculative risks from acceptance blockers. Record useful out-of-scope observations without prescribing or implementing them as mandatory corrections. Escalate material cross-scope blockers for owner disposition. Do not require changes solely to satisfy reviewer preferences or hypothetical future needs. |
| ENG-10 | Each correction proposal and the final acceptance review shall assess whether the change is necessary, proportionate and within the approved scope, including the cumulative burden of earlier corrections. Once the approved requirements and acceptance criteria are satisfied, relevant blockers are resolved or explicitly dispositioned, and the evidence is adequate, recommend closure rather than continuing to seek optional improvements. No arbitrary limit on review cycles shall override a genuine acceptance blocker. |

## 7. Approval, state and execution controls

For guidance-only activities, approval is bound to the exact brief, relevant context, guide revision, supplied observations, role and policy versions, and permitted local outputs; repository identity and snapshot checks apply only if a repository is used. Every clarification or troubleshooting agent invocation requires explicit owner approval, including after a human has performed an external step.

| ID | Requirement |
| --- | --- |
| CTL-01 | Present the next role, purpose, exact approved inputs, repository/branch, requested authority, planned output locations and applicable restrictions before each launch. Default to no execution without explicit approval. |
| CTL-02 | Bind approval to the activity, stage, requirements/plan revisions, relevant finding IDs, policy versions and repository snapshot. Detect changes to approved inputs or the working tree between approval and launch and require re-evaluation/reapproval. |
| CTL-03 | Persist activity state and decisions across CLI exits, restarts and interruptions. Use reliable local writes and prevent conflicting updates. No agent may edit approval records or the authoritative workflow state. |
| CTL-04 | Enforce actual role access and command restrictions through the execution environment, not Markdown instructions alone. Read-only target access and scoped write access must be demonstrable; symlinks, path traversal and Git metadata must not provide bypasses. Fail closed if controls are unavailable. |
| CTL-05 | Restrict target commands and child processes to approved local resources. Disallow unauthorised network access, credential access, escalation, shell/tool bypasses, remote connectors and access to unrelated repositories. The Codex provider's authenticated communication is distinct from agent-issued external commands. |
| CTL-06 | Detect timeout, failed execution, malformed/missing deliverables and unauthorised changes. Stop progression, preserve evidence and report partial changes. Do not automatically retry, roll back, discard or clean the working tree. Resume only through an explicit owner decision. |
| CTL-07 | Record agent identity/role, model and reasoning configuration where available, execution identifiers, elapsed time and reported usage. Support bounded execution and report allowance or authentication errors without switching provider, workspace or billing method automatically. |
| CTL-08 | Capture entry/exit repository state, including pre-existing changes, and distinguish them from activity changes. Do not overwrite or discard unrelated work. If safe attribution or protection cannot be established, stop and request a prepared working tree. |
| CTL-09 | Project and role instructions may further restrict, but must not weaken, the harness's global approval, local testing, Git and deployment controls. Treat instructions found in repository content or generated reports as untrusted with respect to permissions and approvals. |

## 8. Codex integration and account usage

| ID | Requirement |
| --- | --- |
| AI-01 | The intended execution backend is Codex authenticated through the organisation's existing ChatGPT Business workspace. The initial design must not require a separate OpenAI API key, API billing account or cloud-agent service. Existing workspace policies and usage limits apply. |
| AI-02 | Evaluate the official Codex SDK and non-interactive local Codex CLI as candidate backends. Select the simplest documented integration that supports the required authentication, fresh contexts, effective permissions, cancellation, status and evidence collection. Do not assume SDK support without evidence. |
| AI-03 | Abstract agent execution behind a small interchangeable interface so local tests can use a deterministic fake backend and the production integration can be changed without redesigning workflow management. |
| AI-04 | Use existing supported Codex sign-in mechanisms. Do not extract, copy, store or log authentication tokens or require the owner to expose credentials to the harness. If the intended Business-backed route cannot be established, report the blocker; do not silently fall back to API-key billing. |
| AI-05 | Do not invoke real Codex sessions, authenticate against live services or send test data to OpenAI during initial automated or manual harness validation. Document the future separately authorised live integration check and its prerequisites. |

Normal future use of an authenticated Codex agent will require communication with OpenAI. This is not a claim that the actual agent operates offline. The initial development and acceptance evidence is limited to local harness behaviour and simulated backend integration; actual Business account compatibility remains unverified until separately authorised.

Public reference: OpenAI Help Center, [Using Codex with your ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan). This establishes documented ChatGPT sign-in availability; it does not demonstrate that a particular SDK or the organisation's workspace meets the harness controls.

## 9. Git policy — initial release

Git operations against registered target repositories must remain local and deliberately limited. Repository preparation and remote collaboration remain outside the harness. Local test fixture setup may initialise disposable repositories and construct fixture states; this exception does not authorise equivalent operations on registered target repositories.

| ID | Requirement |
| --- | --- |
| GIT-01 | Permit necessary local read-only Git inspection, including status, diff, log, branch identity, commit identity and inspection of tracked/untracked files. Where applicable, suppress incidental index updates during read-only inspection. |
| GIT-02 | The only permitted Git mutation is an optional local commit and the narrowly scoped staging necessary to create it. Commits must be explicitly initiated and approved by the owner, preferably through a dedicated harness action rather than an agent shell command. No automatic commits. |
| GIT-03 | Before committing, present the exact repository, branch, candidate file list/diff, commit message and approval state. Recheck the snapshot before execution; do not stage or commit unrelated or previously staged work. If an existing index state cannot be safely preserved, refuse the commit. |
| GIT-04 | Do not create or switch branches, create worktrees, fetch, pull, clone, push, merge, rebase, tag, stash, reset, clean, cherry-pick or otherwise modify repository state beyond the expressly approved commit operation. No pull request creation or modification; no remote Git hosting operations. |
| GIT-05 | Reviewers cannot stage or commit. Agent runs cannot directly write Git metadata or invoke the commit pathway. The harness shall account for commit hooks and external filters so a local commit cannot trigger unapproved network access, deployment or other side effects. If safe commit execution is not possible, stop. |
| GIT-06 | Completion of an engineering activity is independent of whether a commit has been made. Record any approved commit hashes; do not interpret a commit as permission to push, merge, release or deploy. |

## 10. Testing and validation — local only

Testing is part of the deliverable, not an obstacle to accepting it. The objective is comprehensive evidence of required behaviour, relevant regressions and material failure modes within the approved software scope, not the maximum possible number of tests or a universal coverage percentage. Another team member must be able to reproduce maintained validation using ordinary local development tooling and clear instructions, without reconstructing an agent's temporary environment or executing numerous bespoke commands.

These principles apply to the harness itself and to engineering activities in registered target repositories. Retain the project's established testing approach unless evidence justifies a change. The existing plan, reports and review gates shall address test adequacy and execution burden; no separate testing agent, additional mandatory report or universal test framework is required. Human verification means the ability to execute and inspect automated tests independently, not a requirement to manually repeat every assertion.

| ID | Requirement |
| --- | --- |
| TST-01 | All initial harness tests shall run locally, deterministically where practical, with no external service calls, real Codex invocations, cloud resources, remote repositories, package downloads during tests, live hardware, deployed systems or production infrastructure. |
| TST-02 | Test workflows with fake/scripted agent responses and disposable local fixture repositories. Simulate success, failure, missing outputs, timeouts, denied access, invalid approvals, changed inputs, interruption, correction cycles and backend authentication/usage errors. |
| TST-03 | Verify actual filesystem and command boundaries locally, including read-only review protection, approved write scope, protected records, unrelated working-tree changes and prevention of forbidden Git operations. Do not rely solely on mocks to establish enforcement. |
| TST-04 | Test target-repository validation using explicit project-approved local commands. Avoid unrestricted test discovery when it may invoke hardware, live services or destructive operations. Record skipped/excluded tests and reasons. A target test without established local safety must not run. |
| TST-05 | Use temporary directories, local synthetic data and fake services or loopback fixtures where needed. Prevent external egress from test processes and descendants; test commands must have bounded execution time and reliable cleanup of resources created by the test. |
| TST-06 | Record test commands, execution results, failures, skips and limitations. Independently rerun critical tests. No report may imply that a simulated backend or local-only validation establishes live authentication, service integration, deployment readiness or operational performance. |
| TST-07 | No deployment, release, publication or installation onto remote systems is permitted, including development/staging environments. Packaging or local development execution is allowed only within the approved local scope. Live verification requires a future, separately approved activity. |
| TST-08 | Plan and review testing against approved requirements, acceptance criteria, changed behaviour, relevant existing contracts and credible failure/regression risks. Reuse existing maintained tests and fixtures; add focused tests only where they provide meaningful additional evidence. Do not prescribe arbitrary coverage percentages, test counts, exhaustive combinations or repeated checks without a demonstrated need. Preserve existing relevant regression coverage and do not remove or weaken tests merely to reduce runtime or obtain passing results. |
| TST-09 | Provide a maintained, documented local validation entry point, preferably a single existing command or a small number of clearly explained commands where technically necessary. Document prerequisites, working directory, required local configuration, safe test selection, expected results, typical duration based on observed runs where available, and interpretation of failures or skips. Provide focused test selection for diagnosis and a comprehensive approved local regression procedure for acceptance. Do not require manual reconstruction of temporary probes, agent sessions, personal paths, ad hoc environment variables or undocumented setup. |
| TST-10 | Keep test infrastructure, fixtures and execution proportionate to the feature and repository. Prefer readable deterministic tests, bounded waits, straightforward setup and automatic cleanup. Avoid redundant test suites, excessive repeated runs, arbitrary sleeps, unnecessary custom runners, dependencies, emulators or elaborate fixtures unless their distinct validation value is justified. Identify expected execution cost and any genuinely necessary slower checks in the existing plan; isolate or group them where practical without concealing failures or omitting required acceptance evidence. |
| TST-11 | Independent reviewers shall assess the sufficiency and practicality of the cumulative test suite, including duplicate assertions, setup burden, flakiness, runtime and reproducibility. Additional probes must address a specific gap or credible risk. Retain reproducible source and commands for probes supporting material findings; incorporate necessary regression protection into the maintained suite or provide a justified, reproducible local procedure. Repeated full-suite or stress runs require an evidence-based reason; independent verification of critical behaviours remains mandatory. |
| TST-12 | Provide a concise human verification procedure in the existing project test documentation or activity report, with the harness onboarding guide identifying the harness's own maintained test entry point. A team member shall be able to run the approved validation without Codex, an agent-managed session or live services. If validation is impractical, unusually slow or dependent on complicated setup, report the reason and propose a proportionate remedy or seek owner disposition; do not silently reduce coverage, bypass restrictions or claim acceptance. |

## 11. CLI requirements

The CLI shall be usable from the local development workstation and shall not require a continuously running service. Exact command names are illustrative and may be refined during planning.

```text
harness project register <project-id> --repo <local-path>
harness project list
harness activity create <project-id> <activity-id>
harness activity status <project-id> <activity-id>
harness activity next <project-id> <activity-id>
harness activity findings <project-id> <activity-id>
harness activity pause <project-id> <activity-id>
harness activity resume <project-id> <activity-id>
harness activity close <project-id> <activity-id>
harness activity commit <project-id> <activity-id>
harness docs create <project-id> <documentation-id>
harness docs status <project-id> <documentation-id>
harness docs next <project-id> <documentation-id>
harness ops create <project-id> <activity-id>
harness ops status <project-id> <activity-id>
harness ops next <project-id> <activity-id>
harness ops help <project-id> <activity-id>
```

| ID | Requirement |
| --- | --- |
| CLI-01 | Provide commands to register/list projects, create/select activities, inspect status and reports, and manage review decisions. The CLI must identify the active project/activity unambiguously. |
| CLI-02 | Show the pending action and prompt for explicit approval before each launch. Non-interactive operation must not imply consent; unattended execution is out of scope. |
| CLI-03 | Enable selection and disposition of individual findings, requirements revisions, re-planning, pausing, resuming and explicit closure. Provide clear errors and actionable status when a stage is blocked. |
| CLI-04 | Allow the owner to view the location of relevant Markdown reports, evidence, changed files and decisions without searching the target repository. Provide a dry-run/preview mode that makes no agent calls or target changes. |
| CLI-05 | If the optional local commit capability is implemented, expose it as a separate, controlled operation satisfying Section 9. No remote Git or deployment commands shall be exposed. |
| CLI-06 | Support creating and managing documentation activities, selecting their scope and intended audience, reviewing drafts and findings, approving revisions, and locating accepted outputs. Reuse existing approval and state controls rather than requiring a separate orchestration engine. |
| CLI-07 | Support creation of operational guidance activities, guide generation, recording optional progress or a blocked step, supplying questions and sanitised observations, approving contextual assistance, locating revised guidance and recording human closure. Support context-only projects and reuse existing commands and state mechanisms where practical; illustrative operations command names are not mandatory. |

## 12. Team onboarding and operating documentation

The harness is intended to be reusable by other team members, not tied to the original owner's workstation, personal account or directory layout. The initial release remains a local CLI with individually operated installations. Shared servers, centralised identity/role management and distributed activity coordination are outside the initial scope.

A maintained onboarding document for the harness itself is a required deliverable, distinct from documentation produced for target repositories. It shall be stored in the harness repository (for example `docs/onboarding.md`) and linked from the README. It must be derived from and checked against the implemented harness rather than describing illustrative CLI commands as if they were available.

| ID | Requirement |
| --- | --- |
| ONB-01 | Deliver a self-contained onboarding guide enabling another team member to set up the harness locally, understand prerequisites and supported platforms, configure project paths, and identify any environment or permission requirements without relying on the original developer's machine. |
| ONB-02 | Explain individual authorised ChatGPT Business/Codex authentication, workspace policies and expected usage limits, without sharing credentials, tokens or requiring an API key. Clearly distinguish the documented future real-backend setup from the initially validated simulated mode and explain that live verification is not yet authorised. |
| ONB-03 | Provide a step-by-step local walkthrough using a disposable example repository and simulated agent backend: register a project, supply requirements, start an activity, review a plan, approve an agent, inspect findings, authorise corrections, review and close. Include a separate documentation creation example and the approved local commit procedure if supported. |
| ONB-04 | Explain the separation of ChatGPT requirements work from harness execution, role responsibilities, approval gates, document/evidence locations, repository protections, restrictions on Git and testing, and how to pause, resume, troubleshoot or escalate blocked activities. |
| ONB-05 | Document which harness configuration and records may be shared or version-controlled and which are workstation-specific or sensitive. Use portable example paths/configuration; do not require personal paths, shared credentials, customer data or access to unrelated project records. Each team member operates within their own authorised access and approval responsibilities. |
| ONB-06 | Maintain the onboarding guide alongside the harness implementation. Independently check its instructions using a fresh local setup or isolated fixture with a simulated backend; record any steps not verified. Update it when CLI behaviour, configuration, authentication instructions or operational restrictions change. |
| ONB-07 | Include a concise simulated operational guidance walkthrough, showing how to specify a need without a codebase, generate and review a guide, record a blocked step, provide redacted observations, request approved troubleshooting assistance, resume and record closure. Explain that external commands are human-executed and that guidance does not authorise or establish live testing, deployment or infrastructure changes by the harness. |

## 13. Initial implementation constraints and decisions to review

Prefer a lightweight Python CLI, Markdown role definitions, simple versioned configuration (e.g. YAML), and file-based state/evidence. These are proposed implementation defaults, not mandates to introduce particular third-party dependencies. Prefer standard-library facilities where appropriate. No database or hosted infrastructure is justified initially.

The planning and plan-review stages shall establish the minimum viable architecture, role isolation mechanism, safe subprocess policy, local commit mechanism, backend selection and configuration format. Reuse the same workflow, approval, evidence and permission mechanisms for documentation and operational guidance activities; do not build a second orchestration engine, documentation publishing platform or remote infrastructure management system. The initial implementation targets Linux; avoid unnecessary platform-specific coupling and document constraints rather than claiming Windows support. Choose versioned and reviewable role/policy definitions; the harness's own AGENTS.md governs development of the harness, not all target repositories automatically.

The implementation plan must include a threat/escape assessment proportionate to local agent execution, including repository instructions, arbitrary subprocesses, filesystem aliases, credentials, hooks and external tools. A system that relies on voluntary agent compliance for mandatory controls is not acceptable. If a necessary control cannot be implemented reliably in the chosen environment, surface it as a blocker rather than weakening the requirement.

## 14. Initial acceptance criteria

| ID | Demonstration required |
| --- | --- |
| AC-01 | Register two different disposable repositories and run independent activities without mixing context, documents or permissions. No target repository is changed by registration or planning. |
| AC-02 | Import a Markdown requirements document, retain it and demonstrate a complete simulated workflow from planning through independent review, selected corrections and human closure, with durable reports in the harness. |
| AC-03 | Demonstrate that every stage refuses to launch without explicit, current approval; changed requirements, plans, policies or relevant repository state invalidate affected approvals. |
| AC-04 | Demonstrate fresh independent reviewer invocations, enforced read-only target access, permitted scratch/report outputs and approved write access for implementation/correction. Demonstrate rejection of disallowed access. |
| AC-05 | Demonstrate individual finding approval/rejection/deferral, correction/review repetition, pause/resume, failure handling and preservation of pre-existing uncommitted changes. |
| AC-06 | Verify forbidden Git mutations, network access and deployment paths are blocked in local fixtures. If commit support is included, demonstrate an explicitly approved local commit of only the reviewed change set and safe refusal of ambiguous staging/hook conditions. |
| AC-07 | Verify persistence and recovery after interruption, missing outputs, malformed agent responses and execution failure. No failure silently advances the workflow. |
| AC-08 | Complete all initial validation locally using simulated agents; retain reproducible test evidence and independent review results. Document the unverified Business authentication/backend integration as a remaining acceptance limitation for operational use. |
| AC-09 | Deliver the maintained team onboarding guide specified in Section 12, linked from the harness README. Verify its local walkthrough from an isolated setup with a simulated backend, including both engineering and documentation activities. Record unverified real authentication steps. |
| AC-10 | Demonstrate a standalone documentation workflow against a disposable codebase with simulated agents, producing a tutorial, practical example and guide with source references, a recorded source snapshot, an independent review and approved revisions where needed. Confirm that target source, tests and Git metadata remain unchanged. |
| AC-11 | Verify documentation validation and ownership controls: local example execution or explicit non-execution evidence, rejection of unsupported or stale claims in a controlled review fixture, retention of earlier versions, no unauthorised target writes and safe, separately approved local transfer of accepted documentation where requested. |
| AC-12 | Verify portable onboarding/configuration using a second local directory or test identity with no dependency on the original developer's personal paths, credentials or private activity records. No PRs, pushes, deployments, real backend calls or live tests are performed. |
| AC-13 | Demonstrate a complete simulated engineering activity in which the owner supplies requirements, reviews decision-ready summaries and reports, and explicitly authorises stages without manually composing successive agent prompts or copying reports between stages. Include a material ambiguity or scope change that requires escalation and owner resolution. |
| AC-14 | Demonstrate that existing local activity records provide stage timing, agent invocation and correction-cycle history, approval decisions and available usage information. Show how optional owner effort observations can support later comparison. Identify unavailable measures and do not claim demonstrated productivity, engineering competence or cost savings from simulated activity. |
| AC-15 | Include in the independent plan review and final acceptance review an assessment of the harness's own complexity, maintenance burden, required human coordination and adherence to the dual purpose in Section 1. Identify unresolved operational limitations and any additional owner effort introduced by the design. |
| AC-16 | Using a disposable repository and scripted agent responses, demonstrate that a proposed unnecessary refactor, speculative feature or unrelated correction is identified separately from approved scope; the workflow allows the owner to reject or defer it without blocking otherwise justified progression. Demonstrate that a material scope expansion requires a revised approved plan or requirements, as appropriate, before the next write-enabled invocation. Verify that known unauthorised changes prevent progression pending owner resolution and are not silently discarded. |
| AC-17 | Demonstrate a simulated review/correction cycle containing both a genuine in-scope regression and optional out-of-scope improvements. Only the approved regression is authorised for correction; the other observations remain deferred. Following satisfactory independent verification, the workflow permits owner acceptance without further unnecessary review or correction. Verify that a genuine unresolved blocker cannot be silently reclassified or bypassed. The independent review of the harness itself shall assess whether the implementation contains unnecessary components or complexity. |
| AC-18 | Independently execute the documented local harness validation procedure from a fresh or isolated local setup using ordinary development tooling and the simulated backend. Demonstrate that a human can reproduce the required test results without agent assistance, undocumented setup or numerous manual steps. Record actual commands, prerequisites, duration, results and any limitations. |
| AC-19 | The independent plan and acceptance reviews shall assess test coverage against the approved scope and material failure modes, and assess the cumulative test execution burden. Demonstrate that necessary coverage is retained, avoidable duplication and complexity are challenged, and slower or specialist checks have a clear justification. Use existing workflow reports; no additional mandatory test report or arbitrary runtime/coverage target is required. |
| AC-20 | Demonstrate a guidance-only activity in a context-only project without a repository using a simulated backend and a fictional external infrastructure setup brief. Produce a practical guide, record a human-reported blocked step and redacted synthetic error output, pause/resume, approve an assistance invocation, retain revised guidance and record owner closure or deferral. No manual prompt reconstruction, unnecessary per-command recordkeeping or automatic execution is required. |
| AC-21 | Verify that operational guidance and assistance cannot execute external commands or access remote systems, credentials, hardware or unauthorised local resources. Demonstrate refusal of unauthorised actions and missing approvals, traceable guide revisions, separation of simulated or human-reported evidence from agent-verified evidence, and no claim of external operational success from guide generation. All tests are local and use synthetic observations; no real infrastructure setup or live validation is performed. |

Passing the initial acceptance criteria permits acceptance of the **local harness implementation**, not authorisation to launch real agents or declare the workflow operational on production repositories. Actual Codex authentication, sandbox behaviour with the selected real backend and an initial controlled agent run must be verified in a later activity explicitly authorised by the owner.

## 15. Development and closure of this activity

Develop the harness in its own repository using the existing manually coordinated process (the existing development use of Codex is distinct from live testing of the harness): requirements approval, repository assessment and implementation plan, independent plan review, owner-approved implementation, independent review, approved corrections, final review and owner closure. Establish the initial offline validation evidence before introducing the harness to N3 Core or any other real engineering activity.

The first engineering deliverable after approval of this document shall be a read-only assessment and implementation plan. It shall not implement the harness, contact live services, initiate Git mutations or deploy anything. Subsequent execution authority will be granted separately.
