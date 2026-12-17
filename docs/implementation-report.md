# Engineering Harness — initial implementation report

| Field | Value |
| --- | --- |
| Version | 0.1.0 |
| Date | 12 December 2026 |
| Governing requirements | v0.6, SHA-256 `d6130f6f49a0f53db7b29b388419861856791c8237907d907c099e4844019027` |
| Governing implementation plan | v0.3, SHA-256 `0dbb04075f2a637eb3ecf3519a95b0e87fe7c75ff0520599bf561379c5643724` |
| Scope | P1–P5 initial offline/local source delivery; P3 is incomplete pending isolation/real transport work |
| Status | Implemented local simulated core; ready for owner installation and independent review, **not accepted or operationally enabled** |

## 1. Outcome and authority

The owner authorised initial implementation after reviewing the plan and the separation between engineering process and execution. This is the implementer's report and local verification, not the independent plan or implementation review. No independent review has been performed here. The owner intends to install the delivery and initiate a fresh local Codex review.

The delivery provides one Python CLI/controller, a root-level editable engineering process, private project/activity records and all three supported workflow types. It provides actual state transitions and persisted decisions, not only interface mockups. The simulated provider supplies demonstration outputs rather than performing competent engineering. The first operational release remains dependent on real-backend and isolation work. A working fake-provider workflow is not evidence that the actual agents can deliver correct software or save engineering time.

No existing application repository or development branch was provided or changed. Only disposable local test repositories were initialised and committed as fixture setup. No real Codex program, login or account query was invoked; no live service, production system, hardware, remote Git operation, PR, push, deployment or release was performed. No UI was implemented: P6 is explicitly separate in the approved plan. No Git repository metadata or credentials are included in the delivered archive.

## 2. Implemented scope

| Phase | Result |
| --- | --- |
| P1 — foundation | Installable Python source checkout; `argparse` CLI; independent project profiles and context; context-only projects; owner requirements import/seal/revision; JSON and Markdown activity storage; authoritative root-level Markdown and YAML governance. |
| P2 — orchestration | Shared state machine for all three workflows; strict workflow loading; editable safe process variations; explicit TTY approval before every agent invocation; approval digest and recheck; findings and selected corrections; pause/resume/replan; feedback; closure and abandonment; interrupted/failed run evidence. |
| P3 — execution boundary | Trusted read-only Git inspection, snapshots, protected dirty paths, conservative path checks, scoped synthetic candidate application and journal/diff, per-user repository locks. Scripted provider and proposed Codex argument/schema/NDJSON decoder tested with a trusted fake subprocess. Bubblewrap read-only offline probe supplied but not executed here. **Real provider launch, verified scoped-write OS isolation, authenticated tool separation and actual target tests remain incomplete.** |
| P4 — documentation and operations | Standalone simulated documentation draft/review/revision/acceptance, source references and staleness check, separate approved transfer of new Markdown into a fixture; context-only operational guide, redacted human question, assistance, optional review and human closure. |
| P5 — verification and delivery | Maintained pytest suite; source archive; README, architecture, onboarding, requirements, original plan, this report and independent-review brief. Installed CLI walkthrough completed in an isolated local workspace. |
| P6 — N3 Software Factory UI | Not started or included. Future separately authorised FastAPI/HTML/CSS presentation layer shares the controller and records. |

### 2.1 Design decisions and deviations

- Retain the visible `agents/`, `policies/`, `workflows/` and `templates/` process assets, separate from `src/engineering_harness/`. Use standard-library CLI, JSON state and a single runtime dependency, PyYAML. There is no workflow framework, database, daemon, analytics infrastructure or extra service.
- The YAML schema is deliberately narrow: required roles, stages, outputs and review gates cannot be replaced arbitrarily. Safe extra output types, template references and stopping on a changes-required review can be configured. More significant process redesign requires a reviewed application change. This keeps declarative process definitions useful without treating them as permission grants.
- Use versioned `reports/<run-id>/` directories and a current-artifact index rather than separate report directories per role. Previous reports are retained. The runtime workspace is private and independent of the source checkout by default. `decisions.json` is a derived view of authoritative state.
- Synthetic write stages are restricted to expressly registered, marked disposable fixtures. Simulated result files are trusted data, not executable scripts. The built-in simulated scenario is intentionally small. Arbitrary ordinary codebases can be registered/inspected conservatively but the initial simulation does not assess them or modify them. Do not mark a real repository as a fixture.
- The Codex adapter supplies candidate argument/schema/prompt construction and a synthetic protocol decoder, but `CodexBackend.run()` refuses all actual execution. There is no hidden enable flag, arbitrary command runner or API-key fallback. This is a conservative implementation of the fail-closed boundary, not a fully implemented real integration. Candidate CLI flags and event compatibility remain unverified against the installed version. Actual supervised transport, cancellation and OS candidate source view must be completed and independently verified before real use.
- The Bubblewrap probe is a small offline read-only fixture probe; it does not establish a full scoped-write candidate mount or the split between an authenticated Codex controller and its tools. No simulated test result is counted as OS enforcement evidence. No arbitrary target test command is executed by the harness. Profile test commands are recorded for planning only; safe execution requires the remaining boundary work.
- The initial documentation transfer is intentionally conservative: accepted new Markdown files in disposable fixtures only. Updating existing documentation and executable example transfer are not implemented. A semantic independent review of actual documentation requires the real provider, and synthetic example content is explicitly marked unexecuted.
- Exceptional owner acceptance of an unresolved mandatory blocker is not implemented. Normal acceptance refuses it; the owner may abandon or replan instead. This is more restrictive than the exceptional disposition option in WF-07. The independent reviewer should assess whether the exception needs a deliberately separate future action.
- Optional local Git commit inside the harness is deferred, as allowed by GIT-02 and plan decision D04. Local commits remain a manual owner action. No staging, PR, push, branch creation/switching, remote collaboration or deployment commands exist.
- The initial source-checkout installation assumes local dependencies are provisioned. No standalone binary, wheel with bundled mutable governance, network dependency bootstrap, UI or cross-platform support is added.

## 3. Local validation — actual observations

Environment: Python 3.13.5, Git 2.47.3, PyYAML 6.0.3, pytest 9.0.2 and setuptools 82.0.1 in the authoring environment. No `codex` or `bwrap` executable was found on PATH. The user's Linux workstation and actual Business workspace are not accessible here.

Maintained entry point, from the checkout root with prerequisites installed:

```bash
python -m pytest
```

Executed final source-suite command: `python -m pytest -q` — **25 passed, 1 skipped in 5.95 seconds**. The skip is `test_offline_boundary_probe`: Bubblewrap unavailable. The test verifies explicit refusal when unavailable and would exercise the offline read-only boundary against a disposable fixture when supported. A skip does not establish security acceptance.

An isolated local virtual environment and editable installation were also attempted with `python -m venv --system-site-packages` and `PIP_NO_INDEX=1 python -m pip install --no-build-isolation --no-deps -e .`. The authoring Python itself is in a pre-existing virtual environment; the first nested environment did not inherit its installed PyYAML, pytest or setuptools. No network package installation was attempted. The retry explicitly supplied the authoring environment's already installed package directory via `PYTHONPATH=/opt/pyvenv/lib/python3.13/site-packages`, solely for this container. The offline editable installation succeeded and the installed `harness --version` returned `0.1.0`. During the first test run in that environment, the interactive CLI test overwrote the inherited `PYTHONPATH` and failed to import PyYAML. The test was corrected to preserve the provided dependency path. The final installed-environment suite was rerun: **25 passed, 1 skipped in 5.11 seconds**. On a normally provisioned workstation no container-specific dependency path is required.

The installed console script was separately exercised using a fresh temporary workspace and new disposable repository. A test PTY supplied explicit synthetic `APPROVE` input at each prompt (no production auto-approval option was added). Engineering completed all six invocations including a selected correction and owner closure. Documentation completed two invocations, closure and a separately approved new Markdown transfer. Context-only operational guidance completed the initial guide, synthetic blocked-step question, assistance and human-reported simulated closure. Ten simulated agent approvals and one fixture transfer completed; the expected greeting `Hello, factory!` and transferred guide were inspected. Project and recent activity commands worked. These are implementer observations, not independent review evidence.

### 3.1 Maintained test coverage

| Module | Material coverage |
| --- | --- |
| `test_workflow.py` | Complete engineering flow, multiple projects, optional work declined, repeated corrections, documentation revision/transfer/staleness, context-only operational help and closure. |
| `test_approvals.py` | No launch without approval, stale inputs, invalid process definitions and safe changes, malformed outputs, interruption/recovery, disabled real provider, blocker refusal, reviewed-context change, material ambiguity/scope escalation. |
| `test_repository.py` | Protected unstaged/staged/untracked work, source scope, no real-repo simulated writes, links/path traversal/Git metadata, read-only result enforcement, workspace lock. |
| `test_execution.py` | Candidate CLI arguments, fake local executable and structured event/result decode, provider failure/malformed output; actual offline Bubblewrap probe prerequisite skip. |
| `test_cli.py` | CLI preview/noninteractive refusal, manual handover, actual terminal approval path. |

No unrestricted target test discovery or agent-issued shell command ran. The only test executables are trusted local fixture setup, Python CLI subprocesses and the fake Codex protocol fixture. Local acceptance still needs independent verification of the full required boundary, not merely a repeated passing count.

## 4. Requirements coverage and outstanding gaps

The following maps implementation evidence at requirement-family level. “Implemented in simulation” does not assert verified engineering quality, live operation or full acceptance.

| Requirement family | Evidence and limitations |
| --- | --- |
| OBJ-01–05 | Common CLI/controller and retained activity records; reduced manual prompt/report handoff in walkthrough. Real competence, productivity, cost and proportionality outcomes are unmeasured; independent review pending. |
| PRJ-01–07 | Project profiles, context-only projects, requirements revisions, ordinary local Git registration, source/dirty snapshots, overlap and local locks. Unsupported repo layouts refused; hostile same-user races and full OS isolation not proven. |
| DOC-01–06 | Private file-based project structure, immutable run reports and revision history, decisions, requests, source snapshots, timing and diff. Human must redact inputs; no claim of automatic secret detection or comprehensive real-provider log redaction. |
| WF-01–08 | Three workflows, TTY approval, reviewed plan binding, selected findings, cycles, owner closure. Mandatory blocker exceptions intentionally not supported; no autonomous stage execution. |
| DCR-01–08 | Simulated source-grounded docs and review, version retention, stale detection, separately approved new Markdown transfer to fixture. Real codebase assessment, executable examples and overwrite/update transfer remain unverified or unsupported. |
| OPS-01–06 | Context-only guides/help, optional review, human observations, no execution of guide commands; synthetic guidance only. No live troubleshooting or operational success verified. |
| ENG-01–10 | Role/policy text covers necessity, minimal scope, meaningful tests and cumulative review; workflow enforces exact synthetic paths and explicit dispositions. Semantic quality must be established through real reviews and owner judgement. |
| CTL-01–09 | Approval binding, private state, result validation, failure/recovery, protected fixture scope. Actual OS and authenticated tool isolation, full descendant cleanup and arbitrary safe target-test execution not established. |
| AI-01–05 | Small provider contract, simulated implementation, candidate CLI protocol and fail-closed real backend; Business authentication, compatible actual CLI and real transport remain incomplete/unverified. No API billing fallback. |
| GIT-01–06 | Bounded local read-only Git inspection; no harness Git mutation; optional commit deferred. Fixture setup only uses init/add/commit. Actual agent inability to mutate Git requires OS/tool-boundary verification. |
| TST-01–12 | One local maintained test entry point, deterministic fixtures and bounded subprocesses; observed execution and practical walkthrough. Actual sandbox probe skipped; target tests, complete OS protections and independent reproducibility still required. |
| CLI-01–07 | Project/activity/status/recent/findings, approvals, revision, pause/resume, closure, docs transfer and ops help commands. No unattended approval or remote commands; simulated use only. |
| ONB-01–07 | Maintained README/onboarding, isolated installation and three CLI walkthroughs. Future account setup clearly separated; independent team-member verification outstanding. |

## 5. Initial acceptance evidence

| ID | Status and next evidence |
| --- | --- |
| AC-01 | Demonstrated in local fixtures: two repositories and distinct context, no registration/planning source changes. |
| AC-02 | Demonstrated in simulation: full engineering workflow, reports, correction and owner closure. |
| AC-03 | Demonstrated for simulated approvals and binding/refusal cases; actual real-provider invocation boundary remains unverified. |
| AC-04 | Partial: separate simulated invocations, read-only result checks and exact synthetic writes. Actual OS-enforced read-only/scoped writes and protected records pending. |
| AC-05 | Demonstrated in simulation: finding-level decisions, repeated corrections, pause/resume and staged/unstaged/untracked preservation. |
| AC-06 | Partial: trusted Git read-only fixture checks; actual forbidden subprocess/network/Git boundary probe skipped, no commit feature. |
| AC-07 | Partial: malformed/missing output and interruption recovery, synthetic provider failures. Actual provider timeout/cancellation and recovery during partial real candidate application unverified. |
| AC-08 | Initial local suite and walkthrough performed. Independent review and real-backend limitations outstanding. |
| AC-09 | Onboarding delivered and walkthrough checked by implementer in isolated workspace; independent verification pending. |
| AC-10 | Simulated standalone docs with source references, revision and independent-role outputs. No genuine model assessment. |
| AC-11 | Simulated unsupported claim, revision, stale snapshot and new Markdown transfer/refusal demonstrated; executable example validation and broader safe transfers outstanding. |
| AC-12 | Portable workspace/fixture paths and isolated editable install exercised with locally provisioned dependencies; actual team-member setup pending. |
| AC-13 | Simulated handoff and decision-ready summaries, ambiguity/escalation exercised without manual prompt transfer. |
| AC-14 | Run timing, decisions, correction history and unknown usage recorded. Actual productivity/usage unavailable. |
| AC-15 | Implementer has assessed own complexity; independent plan/acceptance review outstanding. |
| AC-16 | Simulated unrelated/unauthorised changes, scope expansion and replan refusal demonstrated. Real scope enforcement pending. |
| AC-17 | Simulated optional decline, genuine blocker refusal, correction and repeated independent-role checks demonstrated. Independent assessment of harness complexity pending. |
| AC-18 | Maintained procedure executed in source and isolated install; independent workstation reproduction pending. |
| AC-19 | Single suite, no universal coverage count or custom runner. Independent testing-burden/adequacy assessment outstanding. |
| AC-20 | Demonstrated in synthetic context-only operations workflow with blocked-step help and owner closure. |
| AC-21 | Partial: simulated guidance cannot issue external commands or source changes. Actual OS/tool boundary and real provider separation still unverified. |

## 6. Readiness recommendation and next action

**Ready to install and exercise in local simulated mode; not ready for formal acceptance or real engineering execution.** Review the source and verify the maintained suite from the user's Linux environment, including the actual supported isolation probe. Use `docs/independent-review-brief.md` in a fresh ordinary Codex development session to assess implementation, proportionality, test adequacy and acceptance gaps. Review findings with the owner before corrections. In particular, challenge the proposed execution boundary rather than adding speculative infrastructure. Do not enable actual Codex by bypassing the guard.

After the offline core is independently accepted, authorise a separate small real-backend implementation/verification activity: establish the supported Business-authenticated CLI or SDK/app-server contract, verified tool isolation and candidate source view, bounded subprocess handling, target-test safety and structured evidence, then a controlled disposable fixture run. Until those controls are established, real backend remains disabled. P6 is the separately authorised local Nexus N3-branded UI phase and must reuse the same authority and state; it need not wait for live account verification to be developed in simulated mode. No N3 Core feature is authorised by this report.
