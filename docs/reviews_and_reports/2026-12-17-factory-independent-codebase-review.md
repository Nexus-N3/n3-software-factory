# Independent Engineering Harness review

17 December 2026

## Executive assessment

The codebase has a coherent local application architecture and a proportionate foundation for human-directed engineering. CLI and UI share the application service, process definitions remain distinct from execution, specialist invocations require individual approval, and historical evidence is retained. US12 reuses engineering assessment, correction, acceptance and delivery mechanisms. The evidence does not justify a major refactoring programme.

**The full intended Factory requires corrective integration work before operational readiness can be claimed.** Native production dispatch excludes documentation and operational guidance. Engineering and hygiene have implemented native execution paths, but this review establishes neither authenticated isolation acceptance nor genuine specialist competence. Those require separately authorised operational acceptance. The existing controls should remain in force while that evidence is obtained.

Recommended work is bounded. Resolve the product decision about native documentation and guidance, correct contradictory current operating documentation, and optionally retire two prototype provider helpers and their exclusive tests. No demonstrated unused runtime dependency or whole module warrants removal.

This assessment concerns the supplied filesystem snapshot. Git metadata was unavailable. The requested historical and working-tree assessment could consequently only be attempted. Conclusions about external consumers and earlier approvals are qualified below.

## Current architectural assessment

The application comprises approximately 5,900 lines of Python across the source modules. Size alone provides no reason to restructure it.

| Area | Assessment and evidence |
| --- | --- |
| Workflow controller | `workflow.py` owns lifecycle, commissioning, immutable brief references, approvals, findings, recovery and delivery. Its 1,831 lines merit care, but those responsibilities operate on the same activity state. No demonstrated benefit supports splitting them into another framework. |
| Process and specialists | `process.py:11–98` validates three YAML workflows against fixed role, authority, output and transition contracts. It loads six shared policies and specialist texts and hashes the process inputs. This deliberate duplication of safety invariants and editable workflow data prevents configuration from bypassing mandatory gates. |
| Lifecycle and authority | `_request`, `_next`, `_check_result`, `_complete`, `decide`, `proceed` and `close` provide a traceable decision sequence. Process, source, requirements, context, model selection and invocation limits contribute to approval validity. Findings remain individually selected. Mandatory findings cannot be deferred into acceptance. |
| Providers | Simulation and native execution use shared result contracts. Native configuration, compatibility assessment and process supervision address different responsibilities. A separate restricted dispatch guard limits admitted production use. Prototype residue is identified in IR-03. |
| Persistence | JSON state, atomic replacement and local locks suit a single-user local application. Run-specific reports preserve earlier evidence. Derived `decisions.json`, state defaults and report history serve current interfaces and old activities. Removing them requires migration and consumer evidence. |
| Repository and Git | Snapshot, observed-change, delivery-materialisation and commit preparation mechanisms support protected owner work and explicit local delivery. `repository.py:381–418` constructs a delivery tree from committed contents and selected changes. Filesystem snapshots provide entry/exit evidence, with limitations for transient edits. Current requests disclose directory write authority. |
| Documents | `documents.py` retains originals, extracted text and visuals with hashes and bounded input handling. DOCX conversion uses standard-library XML/ZIP handling. PDF conversion uses isolated Poppler processes. These are active paths, so the isolation module and its host dependencies remain necessary. |
| Interfaces | CLI and FastAPI/Jinja2 call the same service. UI security middleware checks Host, Origin, cookie and CSRF capability, bounds form bodies and applies restrictive rendering headers. Preview tickets preserve a separate explicit execution decision. The service expects callers to hold its guard for ordinary operations. |
| Product coherence | Commissioning, reports, direction, clarification, acceptance and Git delivery are connected through engineering activities. Documentation and guidance retain useful simulated lifecycles, with a production dispatch gap described in IR-01. |

### Policies and specialist integration

`workflow.py:450–518` loads the process and supplies the selected role text, shared process texts, original brief, reports, context, findings and direction. `backends.py:272–344` projects those into native context, including shared policies and referenced templates. Provider instructions support ordinary local engineering judgement, meaningful verification, escalation of material scope changes and preservation of owner work. The recent engineering principles are represented in both role definitions and runtime context.

Repeated safety constraints in configuration, controller and prompts have distinct enforcement and explanation purposes. Removing them solely to eliminate repeated wording would weaken traceability. The small clarification exception loads the operational assistant role directly and includes it in the request process hash. No speculative role-definition rewrite is recommended.

### US12 integration

Commissioning creates an engineering activity with `purpose='hygiene'` and starts at independent review (`workflow.py:242–277`). The assessment uses existing read-only reviewer authority. The provider contract distinguishes verified issues, suspected issues, architectural recommendations and unrelated observations (`backends.py:294–327, 403–407`). It requests dynamic-reference and consumer investigation and correction implications.

The controller derives correction scope from eligible findings, blocks protected paths and unsuitable findings, binds subsequent work to assessment context and requires selected corrections to be independently resolved before readiness (`workflow.py:470–489, 1127–1133, 1207–1243`). Manager direction attaches to selected findings. Acceptance receives delivery evidence through the existing native path. There is no fourth workflow, new specialist or separate execution subsystem.

The implementation report accurately describes the limits of its scripted and fake-executable scenarios. In `tests/test_hygiene.py:21–144`, findings and expected deletion are prescribed by the test. The fake acceptance process runs the disposable application from delivery materialisation. This demonstrates useful orchestration and preservation behaviour. It cannot establish whether a specialist discovers unused code correctly or judges external compatibility competently. The scenario stops at commit preview, as the report states.

## Evidence-backed findings

### IR-01 — Native documentation and operational guidance are unavailable through production dispatch

**Classification** Material defect against the full intended product. **Severity** High for those capabilities. **Category** Functional coherence and provider integration. **Confidence** High.

**Locations and evidence** `src/engineering_harness/workflow.py:31–50`, `RestrictedCodexBackend.prepare` at line 54, and `Harness.provider_readiness` at lines 677–707. `require_native_workflow` explicitly requires `activity[1] == 'engineering'` and an engineering or clarification stage. Both supported interfaces obtain their providers through `workflow.load_backend` at lines 87–89. Documentation draft and operational guide contracts exist in `process.py`, but fail the production guard before specialist execution. Direct local calls with valid documentation and guidance role/authority pairs each returned the registered-engineering requirement. These calls launched no subprocess.

**Problem and impact** The intended Factory includes documentation creation and contextual operational guidance. Through current production entry points these activities can receive synthetic responses only. An engineering clarification does not provide their document lifecycle, context-only authority or independent document review. The underlying adapter's broader capability and fake-provider tests do not make those supported user paths operational.

**Proportionate resolution and benefit** The Manager should explicitly decide the admitted operational product scope. If documentation and guidance are required now, commission a bounded extension of the existing guard and readiness handling, preserving their fixed permissions, individual approvals and current workflows. Verify those normal entry points under separately authorised integration acceptance. If they are deferred, present that limitation clearly in current product guidance. This decision prevents unsupported capabilities from being mistaken for completed operational functionality.

**Risk and compatibility** Broadening native admission changes execution authority and needs separate authorisation under repository instructions. Preserve context-only guidance, read-only documentation, historical records and manual external execution. This review grants no such authorisation. An explicitly engineering-only pilot can proceed independently once its own acceptance conditions are met.

### IR-02 — Current architecture guidance contradicts admitted runtime behaviour

**Classification** Justified hygiene correction. **Severity** Medium. **Category** Documentation and operational coherence. **Confidence** High.

**Locations and evidence** `docs/architecture.md:15–34` describes Codex as disabled, the isolation module as a fixture probe only and the repository boundary as fixed. Its B3 section also calls the public guard unconditional. Actual production construction at `workflow.py:87–89` returns `RestrictedCodexBackend`, whose approved `run` reaches `_transport` at line 84. `documents.py` imports `isolated_command` for production PDF extraction. The architecture document additionally claims a fixed 0.177.1 allowlist, while `compatibility.py:1–3` expressly describes the current no-allowlist mechanism. README links this document as current architecture.

**Problem and impact** Maintainers and the Manager receive contradictory descriptions of what can execute, which compatibility mechanism applies and why Bubblewrap remains required. This complicates readiness decisions and creates avoidable investigation work.

**Proportionate resolution and benefit** Refresh the current architecture description and link earlier B2/B3 behaviour as dated evidence. Check the linked onboarding wording for current versus historical scope. Keep earlier reports intact. This is a small documentation correction that makes the operating boundary understandable.

**Risk and compatibility** Avoid treating a documentation correction as authority to widen execution. Historical reports remain evidence of their original development stage. The explicitly historical onboarding section is context, with lower urgency than the current architecture claims.

### IR-03 — Superseded provider command construction and result decoding survive solely for prototype tests

**Classification** Justified hygiene correction. **Severity** Low. **Category** Obsolete implementation and testing proportionality. **Confidence** High for repository usage, medium for external compatibility.

**Locations and evidence** `CodexBackend.candidate_argv` in `backends.py:82–90` constructs older sandbox arguments. `decode_candidate` at lines 356–385 parses a synthetic event protocol. Repository-wide references locate their callers only in `tests/test_execution.py:10–13, 38–67`. Native command construction uses `configuration.argv` at line 214 and native response handling uses `_transport`, supervised execution metadata, strict schema validation and `validate_result`. The earlier B2 independent review also explicitly identifies `candidate_argv` as outside the native execution path.

**Problem and impact** These tests maintain an alternate transport-shaped implementation and can pass while production argv or decoding is broken. They add a small maintenance obligation and make obsolete provider behaviour appear supported. Current native tests already target actual construction and transport.

**Proportionate resolution and benefit** After a brief public-consumer check, remove the two helpers and the tests exclusively exercising their obsolete behaviour. Preserve shared schema, prompt and result validators and the native fake-executable tests. Retain dated reports as historical evidence. This reduces misleading maintenance surface with limited implementation risk.

**Risk and compatibility** The helpers are public class attributes, although no documented supported external API or external caller was found in the supplied tree. Git history and external consumers could not be established. If an actual consumer exists, use a small deprecation step. Do not remove the base backend, restricted subclass or isolation module as part of this cleanup.

### IR-04 — Operational specialist quality and authenticated integration remain unestablished

**Classification** Uncertain observation. **Severity** High readiness significance. **Category** Verification evidence. **Confidence** High about the evidence limitation.

**Locations and evidence** The US12 implementation report's acceptance and validation sections explicitly limit their claims to scripted results and trusted fake executables. `tests/test_execution.py:72–100` replaces native policy RPC with synthetic responses and creates a fake executable. The hygiene test supplies its own findings and fixes. `compatibility.py:21–24` also separates compatibility assessment from authenticated inference and target-specific write acceptance.

**Problem and impact** These checks meaningfully establish controller behaviour, but cannot demonstrate discovery quality, sound engineering judgement, real account/model operation or the full native tool boundary. This review did not inspect private compatibility records or start genuine specialists. Current accepted operational evidence may exist outside the supplied tree, but is unverified here.

**Proportionate resolution and benefit** Obtain and review the current installed-contract and target-layout acceptance evidence, then conduct the separately authorised small engineering activity on a disposable project through normal Manager entry points. Include actual implementation, independent review, selected correction if applicable and reproduction from delivered contents. Add a hygiene assessment with independently known usage and compatibility facts when claiming US12 specialist competence. Use existing acceptance procedures and records.

**Risk and compatibility** This is an acceptance obligation, with no demonstrated need for more test infrastructure or an indefinite development programme. Existing historical evidence must remain available. No live execution was authorised by this review.

## Recommended corrective scope and prioritisation

| Priority | Scope | Cost, risk and expected benefit |
| --- | --- | --- |
| Before claiming full product readiness | Decide and address IR-01 | Bounded integration work if native documentation/guidance are commissioned. Authority implications require explicit Manager direction. |
| Before genuine engineering use | Resolve IR-04 evidence gap through existing acceptance procedures | Primarily validation effort. Existing external evidence may reduce the work. Establishes that the installed system works beyond synthetic responses. |
| Worth doing now | Correct IR-02 current documentation | Low cost and low implementation risk. Clarifies operational limits. |
| Safe to defer | IR-03 prototype cleanup | Small maintenance benefit. Check external consumers first. It does not block an authorised engineering pilot. |
| No engineering work justified | Controller decomposition, database adoption, another workflow engine, wholesale test consolidation or role rewrites | No demonstrated defect or maintenance benefit supports these changes. |

No dependency removal is recommended. PyYAML serves process loading. FastAPI, Uvicorn, Jinja2 and markdown-it serve the optional UI. Pytest and HTTPX serve maintained verification. Standard-library parsing avoids extra DOCX libraries. Linux process supervision, Git, Bubblewrap, Poppler and prlimit have identifiable roles. UI onboarding documents PDF host prerequisites. Node is used for focused JavaScript checks through an installed runtime, with optional `NODE_BINARY` selection.

The documented editable installation keeps root governance discoverable. `cli.py:118` defaults the process root relative to source and supports explicit override. A standalone wheel does not package root governance under `pyproject.toml:28–29`. That is a packaging limitation if standalone distribution becomes a requirement. The documented checkout/editable setup does not establish a current packaging defect. No lockfile or new installation mechanism is recommended on this evidence.

## Functionality and compatibility to preserve

- Individual invocation approvals, exact request binding, stale-preview rejection and explicit finding decisions.
- Mandatory finding gates, separate independent assurance, Manager acceptance and separate local Git approval.
- Original requirements, approved direction, report revisions, failed executions and old activity defaults.
- Read-only documentation and explanation, context-only operational guidance and human execution of external steps.
- Protected pre-existing staged, unstaged, ignored and untracked work, explicit adoption and delivery containing only accepted paths.
- Scope checks, environment protections, process cleanup and explicit reconciliation following interrupted or unknown executions.
- Shared CLI/UI state, historical option spellings, additive approval versions and old report ordering fallbacks.
- Shared policies and roles as independent organisational assets, with fixed safety invariants enforced in code.
- Source and delivery snapshots as distinct evidence. Private full evidence and bounded specialist context serve different consumers.

Reference searches found apparent single-use definitions that are framework hooks, including FastAPI route handlers and the YAML loader override. They remain necessary. No whole unused module was demonstrated. Default simulation, old activity fallbacks and compatibility fingerprints have active purposes. Removing them based on naming or reference count would be unjustified.

## Verification performed, actual results and limitations

The review mapped source modules, workflows, policies, specialists, templates, configuration, examples, maintained tests and implementation reports. It traced commissioning, prompt construction, result validation, hygiene scope, finding decisions, acceptance, native admission, repository delivery, document extraction and interface guards. Source inspection was risk-based, with focused reads and reference searches across the repository. It was not an exhaustive line-by-line proof or a dependency vulnerability audit.

`git status --short` returned exit 128 with “not a git repository”. No Git history, diff, uncommitted-work classification or prior source baseline could be verified in this environment. Files present in the snapshot were reviewed as supplied. No Git state was changed.

The completed maintained verification command was

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider \
  --basetemp=/tmp/factory-independent-review-tests \
  tests/test_hygiene.py::test_general_hygiene_clean_result_and_read_only_guard \
  tests/test_approvals.py tests/test_workflow.py
```

Result was **15 passed in 14.83 seconds**, with one existing Starlette TestClient deprecation warning about HTTPX. This covered simulated hygiene acceptance and its read-only guard, approval and process restrictions, blocker handling and shared workflows. It establishes no authenticated execution claim.

A second focused command selected `tests/test_hygiene.py::test_hygiene_with_findings_and_delivery`, with bytecode/cache disabled and scratch base `/tmp/factory-independent-review-hygiene`. It produced no result during the observation period and was interrupted through its tool session, ending with exit 130. The cause was not established. This result is **unverified**, and does not reproduce the implementation report's earlier HTTP/fake-provider pass. No application defect is inferred from that incomplete run.

A read-only AST/reference screen identified definitions with a single textual occurrence. Inspection confirmed framework-dispatched handlers and loader hooks, avoiding false removal findings. Direct calls to the native admission function confirmed both non-engineering activity kinds are rejected before private-record reads or process launch.

The reported 274-pass regression result was read as earlier acceptance evidence and was not rerun or independently reproduced. Real specialists, authentication, remote services, operational guide commands, actual target repositories and the running Manager application were outside this review's verification. No dependencies were installed. Transient test data and this report reside under `/tmp`. Application source, tests, configuration, documentation and historical workspace records were not edited.

## Overall operational recommendation

The architecture supports a bounded engineering pilot once current compatibility, isolation and real execution acceptance evidence has been independently established. The review found no basis for a major refactor before that pilot.

The complete intended Factory has a material functional gap in native documentation and operational guidance. Resolve its product scope and commission the required bounded integration if those capabilities are required at launch. Correct the current architectural guidance before relying on it for operational decisions. Prototype helper cleanup can follow ordinary use. Full operational readiness cannot be endorsed from the supplied source and simulated evidence alone.
