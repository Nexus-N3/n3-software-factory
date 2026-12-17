# Architecture — local Software Factory

## Boundaries

```text
Owner-authored Markdown + project context
             |
             v
CLI -> Harness application service <--- root-level governance
             |
        approval digest / lock
             |
      provider result contract
      (simulation or explicitly approved native Codex)
             |
      validated results + observed native tree changes
      (fixture-only patch application for simulation)
             |
     local JSON state / Markdown / evidence
```

The process is maintained independently of its execution. `agents/`, `policies/`, `templates/` and `workflows/` are authoritative in the source checkout, and `process.py` checks the narrow YAML schema. It validates permitted roles, outcomes, required outputs and transitions, keeping authority invariant in the controller. Safe additional output types and stopping on review findings can be declared; arbitrary stages or executable configuration are not supported. The workflow service is shared by all three workflows and by the CLI and local FastAPI/Jinja2 UI. No scheduler or remote service is introduced.

| Module | Responsibility |
| --- | --- |
| `cli.py` | Command parsing, explicit interactive approval, readable status, project and recent activity views. |
| `workflow.py` | Registration, lifecycle, request construction, finding decisions, stage transitions, acceptance, transfer and recovery. Public service operations are called under the workspace guard; CLI and UI preserve this contract. |
| `process.py` | Root-level governance discovery, YAML validation, process digest and mandatory execution contracts. |
| `storage.py` | Safe identifier/path checks, atomic file writes, hashing and local locks. |
| `repository.py` | Trusted bounded Git reads, source/Git identity snapshots, registered native repository eligibility, observed/cumulative changes and separate simulated application. |
| `backends.py` | Existing provider contract, simulation, strict Codex transport/result validation; production dispatch admits fixed registered workflow contracts. |
| `configuration.py` | Versioned factory/specialist/invocation selection, reviewed catalog, executable identity and native argv/profile construction. |
| `execution.py` | Short-lived Linux subprocess supervision, bounded pipes, sanitised events, cancellation, subreaper cleanup and parent-death handling. |
| `isolation.py` | Bubblewrap isolation for PDF extraction and disposable offline boundary probes. Native Codex uses its verified permission profiles. |

## State and evidence

```text
<harness-home>/projects/<id>/
  project.json
  context/*.md
  activities/<activity>/
  documentation/<activity>/
  operations/<activity>/
    requirements.md
    requirements-history/r001.md
    reports/<run-id>/<report>.md
    evidence/runs/<run-id>/request.json
    evidence/runs/<run-id>/result.json
    evidence/runs/<run-id>/repository-after.json
    evidence/runs/<run-id>/candidate.json     # if synthetic writes proposed
    evidence/runs/<run-id>/changes.diff
    evidence/runs/<run-id>/application.json  # if synthetic writes applied
    state.json
    decisions.json
```

All activity kinds use this structure. The reports map in state points to the latest report of each type; old runs are preserved, not overwritten. Authoritative state records stage, status, source baseline, protected paths, selected findings, revisions, timing, provider/usage (unknown in simulated runs), events, decisions and artifacts. No analytics or database. A single workspace lock serialises CLI actions; per-user repository locks also serialise repository-linked invocations and transfers across workspaces. This is not a multi-user/distributed locking protocol. A live external editor can race; snapshot checks do not constitute protection against a malicious same-user filesystem actor.

## Execution and approvals

Each stage builds an explicit request with approved inputs, process text, project context, source snapshot, allowed output names and selected file paths. The CLI previews it and requires `APPROVE` from a TTY. Re-read all inputs and compare the digest before invoking the provider. Persist approval and running state first. Every new stage is a new invocation; no reuse of prior conversational context. The reviewed-plan binding includes requirement, process, context, feedback and scope; a changed binding prevents implementation. Findings are controlled by the owner; reviewers can recommend and verify but cannot grant authority. Unresolved demonstrated blockers cannot be silently bypassed. Closure records human decision, and abandonment is separate.

The scripted provider is trusted in-process fixture data: it does not execute arbitrary scripts, target tests, agent shell commands or external instructions. `--script` loads a synthetic JSON result, not executable Python. Results have an explicit outcome, exact named artifacts, optional findings/resolution IDs, plan scope, synthetic change mapping and optional metadata. Unknown fields or invalid types fail closed. No result can change state directly. Simulated writes require a marked registered disposable fixture, exact allowed paths, protected baseline and no drift. A journal records file application progress. Reports, diff and source after-state remain in the workspace. Documentation transfer is limited to accepted new Markdown files in a fixture.

Git inspection uses built-in read operations and avoids external diff/filter drivers and incidental index updates. Ordinary repositories only; unsafe aliases, unsupported index entries and partial/shared checkouts are refused. The controller performs local Git preparation and accepted delivery only through separate explicit approvals. Specialist invocations preserve Git metadata. Snapshot hashes and pre-application checks do not replace an OS sandbox for actual agents. Current CLI has no facility to run user-supplied shell commands.

## Native provider and persistent repository boundary

The base `CodexBackend.run()` rejects direct execution. The production dispatcher constructs `RestrictedCodexBackend`, which admits the fixed registered workflow combinations described below after readiness, compatibility, effective policy and exact invocation approval checks. Simulation retains its fixture application mechanism. Native transport uses `configuration.argv`, supervised execution metadata, strict schema validation and shared result validation. Superseded prototype argv and decoder helpers have been removed.

Registered engineering and documentation targets use supported local repository layouts. Engineering implementation and correction have repository-directory write authority with scope checked after supervised processes stop. Documentation and other repository-reading roles have read-only access. Operational guidance receives supplied context only. Source snapshots, protected environment grants and separate Git approvals preserve the existing boundaries. Acceptance can materialise the proposed delivery for independent verification.

Approvals bind the executable/package hashes, configuration/catalog/settings
revisions and provenance, role, native profile/environment/dependencies, source/Git
identity, scope/findings, approved context/reports/tests, schema and limits. Settings
resolution is invocation override → specialist default → factory default. The initial
preference is `gpt-6.1-sol` / `medium`; the admitted efforts are
`low`, `medium`, `high`, `xhigh`, `max`. Bundled `ultra` is excluded because its
metadata associates it with automatic task delegation. Bundled support does not
establish account availability. No fallback is implemented. Legacy
non-null project model fields require explicit reconciliation into the new settings.

Private requests retain full snapshots and execution evidence. Codex receives a
separate specialist context projection: objective, applicable instructions/policies,
scope, reports/findings, project context, tests, expected outputs and a concise
repository summary. The effective prompt hash/size are approval inputs. Prompt
limits are checked before offering execution approval and again by the adapter;
full per-file/index/metadata snapshots are not model context.

`execution-settings.json` in the private harness home stores factory and optional
specialist defaults. `configuration.settings`, `resolve` and `save_settings` expose
the underlying interfaces. Save under the existing controller guard with the
expected settings revision. `CodexBackend(overrides={...})` supplies invocation-only
settings. The CLI and UI expose these settings through the same shared application service.

The native configuration uses B1's `:minimal` reads with `/etc`, `/nix/store` and
`/run/current-system/sw` denied, narrow executable/helper/dependency reads, scratch
writes and read-only Git/environment directories. Authentication uses the native
ChatGPT store; no token is read, copied or extracted by the harness. Provider and
tool environments are distinct explicit allowlists. No inherited keys, sockets or
API-key variables are forwarded. Named permission tables are whole TOML overrides;
the older `--sandbox` flags are not mixed with them. Intended tool suppression uses
ignore-user-config/rules, strict parsing and explicit overrides. Effective managed/account/project configuration and tool inventory are validated before invocation. Installed compatibility and applicable target-layout acceptance remain prerequisites. Authenticated operational acceptance is separately authorised, and configuration generation alone does not establish confinement.

A short-lived Python supervisor becomes a Linux subreaper, launches one fresh
non-interactive ephemeral CLI process and drains stdin/stdout/stderr under one
deadline. It retains only bounded event categories, byte counts, available integer
usage, reported configuration and classified outcomes. It retains bounded private stderr and final-response diagnostics, with sanitised UI progress. Parent-death signalling, pidfds and start-time
identity checks protect cleanup/cancellation against stale PIDs. Detached children
are adopted and killed/reaped before source inspection. Failure to establish cleanup
marks repository state unknown; no successful progression is possible.

Each native run retains `request.json`, `result.json` when valid, `execution.json`,
`outcome.json`, `repository-after.json`, `changes.json` and `cumulative.diff` under
its run directory. The approved request contains repository-before and initial
activity evidence. `changes.json` has per-invocation and cumulative hashes, change
kinds and unambiguous exact-content rename hints. It does not form a replacement
source history. Tracked diffs come from controlled Git reads; added/untracked files
have path/hash/size/mode evidence. The first native entry baseline is persisted
before invocation and retained through failures, cancellation, interruption,
reconciliation and replanning. Later owner input is recorded separately with
reconciliation provenance; unknown authorship remains unknown. Ignored source is inspected except installed
`.venv`, `venv` and `node_modules` contents. Environments are native read-only grants,
not recursively hashed per invocation. Top-level environment exclusions are passed
to Git before ignored-file collection; arbitrary ignored output remains observed.
Trusted Git reads drain bounded stdout/stderr under a deadline. Bounded
unsupported/unsafe layouts block.

Failures retain actual source. Interrupted records consult live supervisor identity
and available terminal evidence; active supervisors block recovery. `Harness.progress`
reads without calling mutating `state()`, and `Harness.cancel` operates outside the
workflow lock. Between-stage source/Git drift blocks, invalidates approvals and
enters reconciliation without adopting the new expectation. `reconciliation_preview`
/ `reconcile` bind explicit owner adoption to current state and restart planning.
For unknown cleanup, `confirm_processes_stopped(..., reason)` records the owner's
statement before any repository preview. The confirmation binds the run/execution
evidence; live supervisors or changed execution evidence block it. `reconcile`
no longer accepts an inline `processes_verified_stopped` flag. Generic resume/replan
cannot clear reconciliation. Successful preceding activity edits remain expected;
an initial unrelated protected edit blocks native writes.

The owner B1 command probes passed. They do not prove authenticated tool isolation,
all network routes, patch/file tools, managed configuration, account availability or
real exec compatibility. No real provider trial was performed during B2. Current admitted production workflows still require independent operational acceptance and explicit invocation authority. See [the B2 implementation report](reviews_and_reports/2026-12-15-restricted-codex-b2-implementation-report.md).

Current compatibility assessment detects the installed standalone package and binds acceptance to executable identity, configuration, transport and assessor fingerprints. There is no release allowlist. Upgrades and contract changes invalidate earlier acceptance. Scoped engineering writes also require accepted target-layout verification. Historical B1/B2 reports retain the evidence and limits of their original development stages.

## UI refinement (15 December 2026)

The local FastAPI adapter in `web.py` serves Jinja2 templates with CSS and minimal JavaScript. JSON/Markdown state and the shared CLI/UI controller remain authoritative. Document navigation groups report filenames into logical documents and sorts revisions by recorded run order. Legacy activities fall back to their identifier when no `display_name` exists. History is composed from retained events, decisions and observations; reads do not mutate records.

New saves increment an additive `approval_version`, included in invocation and documentation-transfer approval bindings (missing values default to zero). Transfer requests also bind the activity identity, accepted artifact/closure references, repository, proposed changes and source snapshot. The exact approved transfer request is retained with its existing transfer evidence. This invalidates an outstanding preview after a mutation, even when the resulting content returns to its earlier value. The existing reviewed-plan binding format remains compatible.

New feedback, reopened feedback and finding decisions after final engineering/documentation review return the activity for an explicit new independent review. While paused, the controller preserves the pause and changes the saved resume destination to awaiting review. Marking feedback resolved or deferred is an administrative owner response: it does not create another review requirement or clear one already pending. Every feedback status change still increments the approval version and retains its reason/history. Mandatory finding checks remain separate. Operational guidance retains its existing human-action and optional guide-review contract.

Owner closure decisions now link their immutable report path and record its creation time. Document navigation orders closures using these decisions; legacy reports are correlated with recorded owner reasons. If legacy provenance is incomplete or repeated reasons are ambiguous, file timestamps provide a fallback, with the authoritative current artifact always selected as latest. Older files are never rewritten. Dashboard attention orders running work first, then blocked work, acceptance decisions, human action, requirements handover and other awaiting work; oldest recorded waiting timestamps come first within a status, with identity as a tie-breaker. History reuses its existing event aggregation.

Finding evidence stays unchanged; presentation derives pending/approved/rejected/deferred/resolved status from existing persistence fields. No database or schema migration is required. Existing immutable reports remain intact; newly generated review and closure reports include structured finding summaries.

## B3 presentation integration

The maintained CLI/web adapter calls shared `execution_settings`,
`save_execution_settings`, `provider_readiness`, `progress`, `cancel`,
`invocation_history`, `recovery_readiness` and existing recovery/approval contracts.
Simulation resolves the same catalog/default hierarchy as native requests, making
configuration evidence consistent without implying a model ran. No model catalog
is duplicated in the frontend. Settings saves use expected revisions under the
existing guard. Invocation overrides remain ephemeral and approval-bound.

The existing UI single-use ticket stores the provider/overrides used to construct
the shared request digest; the worker reconstructs exactly those selections.
A newer run preview invalidates older tickets for that activity. Configuration
revisions and all existing process/repository binding checks still apply. An executable native ticket requires current provider readiness. Each approval authorises one invocation. There is no live-enable setting.

Progress GET and cancellation POST avoid the execution-held controller guard;
other mutations retain it. Cancellation additionally requires the displayed active
run identity. Unknown-termination statements can bind an expected run and execution
digest; both presentation layers supply them, while the existing shared recovery
operation separately checks supervisor/evidence state before any source preview.
Repository adoption uses the existing preview digest, approval ticket, owner reason
and reconcile operation. Readiness only reads local metadata/private records.

Fixed allowlisted stored artifacts extend document navigation and invocation
history; no target-file-serving route exists. Each displayed artifact is bounded
and escaped, with full approval evidence in expandable details. Existing HTTP
Host/Origin/session/CSRF and safe Markdown controls remain. One local worker,
existing polling, persistent repository architecture and all independent review
and owner approval gates are retained. Native acceptance remains separate.

## Current admitted native workflows

The shared production dispatcher admits registered engineering stages and engineering clarification, documentation draft/review/revision, and operational guide/assistance/review. Each combination must match the fixed workflow stage, specialist and authority in `process.py`, the stored activity and the exact recorded invocation approval. CLI and UI use the same guard, readiness checks, structured results and supervised transport.

Documentation specialists receive read-only repository access. They retain reports in the Factory and require independent document review before Manager closure. Documentation transfer remains a separately approved existing operation with its fixture restrictions.

Operational specialists receive supplied context with no repository or dependency grants. Their native working directory is `/`, keeping project configuration discovery outside the registered repository. Shell and inherited external tools are disabled, command networking is disabled, and operational commands are instructions for a human to execute. The temporary transport scratch area remains available for provider output. Operational activities can belong to projects without repositories. Human observations can lead to separately approved assistance or guide review before closure.

Native compatibility and effective invocation policy validation remain mandatory for every workflow. Genuine authenticated execution, specialist competence and operational readiness require separate Manager-authorised acceptance. Fake-executable tests establish orchestration behaviour only. Source-file scope for engineering writes is checked against entry/exit evidence, while native profiles enforce repository directory and protected environment boundaries.

PDF import uses `documents.py` and production `isolation.isolated_command`. Poppler (`pdfinfo`, `pdftotext`, `pdftoppm`), Bubblewrap with usable namespaces, and `prlimit` must be available on the host. Extraction runs in a local sandbox without command networking and retains original documents, bounded text/visuals and extraction notices. DOCX, Markdown, plain text and image inputs follow the existing bounded ingestion path.
