# Independent codebase review corrections

17 December 2026

The authorised IR-01, IR-02 and IR-03 corrections are implemented. Focused fake-provider validation passes. Independent correction review, the complete maintained regression suite and genuine operational acceptance remain pending. IR-04 remains a separate Manager-authorised obligation.

## Findings and underlying causes

### IR-01 — Native documentation and operational guidance

Confirmed and corrected. The original production guard admitted engineering stages only, and the request, readiness, approval-record lookup and observation paths assumed engineering activity directories or a repository.

The existing restricted dispatcher now admits the stages belonging to each of the three fixed workflows. Every stage must match its specialist and authority in `process.CONTRACTS`, the registered project, stored activity kind, current stage, purpose and repository identity. Engineering clarification remains an engineering-only exception. Invocation execution still requires the current recorded approval, matching request digest and transport run identity. Scoped engineering writes retain target-layout acceptance requirements.

Documentation drafting, independent document review and selected revision now reach that dispatcher through the shared CLI/UI service. They receive read-only repository grants, supervised execution and entry/exit source observation. The existing document findings, revision, review, report and closure lifecycle remains in use. Documentation transfer retains its existing separate approval and disposable-fixture restrictions.

Operational guide, assistance and guide review now work for both repository-linked and context-only projects. Requests contain supplied context, no repository grant and no dependency reads. Their working directory is `/`, which avoids using the registered repository for native configuration discovery. Existing scratch output authority remains. Native configuration explicitly rejects context-only requests that attempt repository or dependency grants. Shell tools, command networking, inherited MCP/apps/plugins and agent delegation retain their existing disabled configuration. Human operators execute external guide commands.

Post-run context-only handling records empty repository evidence after process cleanup is established. It avoids repository inspection. Failure handling and reconciliation support activities without a repository, including explicit process-stop confirmation when cleanup is unknown. A failed context-only response with established cleanup can be inspected and explicitly replanned through existing operations.

No new workflow, specialist, provider adapter, execution subsystem or dependency was introduced. The default simulation and historical activity formats remain supported.

### IR-02 — Current documentation

Confirmed and corrected. `docs/architecture.md` contained several current-tense descriptions from the B2/B3 development stages. It now describes restricted production dispatch, registered repositories, separate local Git approvals, current compatibility fingerprints, actual settings interfaces and production PDF isolation. It records current workflow permissions and separately authorised operational acceptance requirements.

CLI onboarding retains the explicitly historical B2 section while identifying its time-bound claims and linking to current behaviour. Its architecture anchor and simulated Git wording were corrected. CLI and UI onboarding describe native documentation and operational guidance, context-only authority, approvals and remaining acceptance prerequisites. The security policy's opening admission sentence now includes the two authorised workflow kinds. Its authority and external-operation restrictions remain in force.

Historical implementation and acceptance reports were preserved.

### IR-03 — Superseded provider helpers

Confirmed and removed. Searches across source, tests, examples and current documentation found callers of `CodexBackend.candidate_argv` and `decode_candidate` only in their exclusive prototype tests. Earlier reports identified the argv helper as outside native execution. No configuration-driven or dynamic reference was found. Git history was unavailable, and external consumers could not be exhaustively established. No documented public consumer contract for these prototype helpers was found.

The removed argv helper constructed superseded sandbox flags. Production uses `configuration.argv`. The removed decoder parsed synthetic events independently. Production uses supervised execution metadata, strict response/schema validation and shared semantic validation in `_transport`. The two exclusive prototype tests were removed. Shared schema, prompt and result validators, backend classes, current native fake-executable integration tests, isolation and supervision remain.

Removal carries a small residual compatibility risk for an undocumented external caller. No migration of persisted activities is necessary because records do not invoke these methods.

## Changed files and justification

| File | Reason |
| --- | --- |
| `src/engineering_harness/workflow.py` | Fixed workflow admission, correct activity-directory lookup, readiness, repository-free context requests and observation/recovery handling. |
| `src/engineering_harness/configuration.py` | Reject context-only resource grants and skip the Git prerequisite for context-only provider execution. |
| `src/engineering_harness/compatibility.py` | Build the representative context-only fingerprint profile without a repository. Existing assessment mechanisms are reused. |
| `src/engineering_harness/backends.py` | Remove the two obsolete prototype methods. |
| `tests/test_activation.py` | Exercise actual production dispatch, document revision and review, operational assistance/review, CLI and UI entry points, replay rejection, invalid authority combinations, resource-grant rejection and failed response/source-write behaviour. |
| `tests/test_execution.py` | Remove exclusive prototype tests and update the context-only working-directory assertion. |
| `tests/test_compatibility.py` | Align the representative context-only request with its enforced absence of a repository grant. |
| `policies/security.md` | Align the admission description with the authorised workflow scope. |
| `docs/architecture.md` | Correct demonstrated current architecture contradictions. |
| `docs/onboarding.md` | Correct current/historical boundaries and document practical native workflow use. |
| `docs/ui-onboarding.md` | Correct obsolete guard/version statements and explain current workflow authority. |
| This report | Record dispositions, validation, limitations and acceptance assessment. |

## Validation and observed results

Commands ran from the Engineering Harness source root. Tests used disposable local projects, synthetic compatibility records and trusted fake executables. No genuine Codex specialist, authentication or remote service was started. Bytecode writes and pytest's repository cache were disabled.

The final admission/interface run was

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider \
  tests/test_activation.py -k 'not http' \
  tests/test_execution.py::test_native_documentation_and_context_only_authority
```

**39 passed, 1 deselected in 25.61 seconds.** The deselected case uses HTTP TestClient startup. Maintained direct endpoint/worker/template tests exercised UI preview tickets, explicit approval, production dispatch and replay rejection for the new admitted kinds. CLI commissioning, preview and interactive approval were exercised as well. These endpoint tests do not establish HTTP middleware behaviour.

The workflow/execution regression command was

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider \
  tests/test_approvals.py tests/test_workflow.py \
  tests/test_activation.py::test_context_only_native_configuration_rejects_resource_grants \
  tests/test_hygiene.py::test_general_hygiene_clean_result_and_read_only_guard \
  tests/test_execution.py -k 'not offline_boundary_probe'
```

**60 passed, 1 deselected, 1 warning in 58.25 seconds.** The offline Bubblewrap boundary probe was excluded from this focused run. The existing warning concerns Starlette TestClient's HTTPX deprecation. These checks cover engineering and clarification, simulated documentation/operations and hygiene, native result handling, source boundaries, supervision, interruption, cancellation and recovery.

The affected compatibility module was verified with

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider \
  tests/test_compatibility.py
```

**68 passed in 2.00 seconds.** These are synthetic compatibility tests and establish no acceptance of the actual installed Codex contract.

An earlier admission run passed 36 tests before the final resource/failure cases were added. An initial new document-revision fixture failed because it reissued the same finding ID during the second review. Its scripted response was corrected to resolve the existing selected finding. The final run passes without weakening production finding checks. An initial mixed hygiene/execution run was interrupted before reaching the other selected cases because TestClient startup stalled, as described below.

Source and changed-test Python syntax was parsed successfully. Reference searches confirmed removal of the prototype helpers from maintained source/tests. The complete regression suite was deliberately deferred to independent correction review, as requested.

### Previously interrupted hygiene test

The original `tests/test_hygiene.py::test_hygiene_with_findings_and_delivery` was retried unchanged using the maintained pytest runner, with `-o faulthandler_timeout=35`. A traceback showed the main thread waiting in `anyio.from_thread` / `starlette.testclient.TestClient.__enter__` at `tests/test_hygiene.py:86`. No activity request had begun.

A scratch-only comparison used a minimal `FastAPI()` and `TestClient` with no Factory imports and a five-second faulthandler trace. It stalled at the same startup boundary. Both isolated sessions were interrupted and ended with exit 130. The scratch minimal probe had an attempted 12-second interrupt timeout and required tool-session interruption to finish.

This reproduces an environment/dependency startup limitation independent of Factory workflow code. The exact host or dependency cause remains unestablished. The hygiene test has not passed in this environment and was neither weakened nor replaced. Its HTTP/delivery scenario must be rerun in the normal development environment. The separate simulated hygiene scenario passed in the focused regression command.

Scratch evidence is available in `/tmp/factory-corrections-focused.log`, `/tmp/factory-minimal-testclient.log`, `/tmp/factory-corrections-admission-final.log`, `/tmp/factory-corrections-regressions.log` and `/tmp/factory-corrections-compatibility.log`.

## Preservation and review limitations

`git status --short` again returned exit 128 because this environment has no accessible Git repository metadata. Git history, staged/unstaged classification and a cumulative Git diff could not be inspected. No Git metadata was initialised or modified to compensate.

A SHA-256 manifest of existing project files was saved before edits at `/tmp/factory-corrections-baseline.json`, excluding installed environments, caches and Git metadata. Final comparison identified only the eleven authorised source, test, policy and current-documentation files listed above. The new corrections report is the sole additional deliverable. Existing historical review reports, including the independent review, match their starting hashes. This verifies preservation relative to the supplied filesystem snapshot, while owner-change attribution remains limited by unavailable Git metadata.

No historical activity records, owner target repositories or running application processes were modified. The Manager's running application was not stopped, restarted or replaced. Tests created isolated subprocesses and disposable workspaces only. No package installation, commit, push, merge or deployment occurred.

## Compatibility and operational prerequisites

Changes to `backends.py`, `configuration.py` and the assessor change the installed-contract fingerprint. Earlier installed compatibility acceptance becomes stale. Engineering write-profile acceptance also binds the current compatibility contract and must be reassessed and explicitly accepted where required. Documentation has read-only target authority. Operational context-only execution receives no target authority and requires no target write profile.

The shared security policy text changes the process digest. Existing activities retain their earlier evidence and may require an explicit replan/new process baseline before another invocation. This uses the existing process-change gate and preserves history.

The Manager must load the updated application code when ready. This activity left the running process in place. After independent correction review and the maintained regression run, use existing installed compatibility verification and explicit acceptance procedures before separately authorised genuine execution. IR-04 includes real model/account operation, tool isolation acceptance, specialist judgement and independently reproduced delivery quality. Fake executables do not establish these outcomes.

## Practical walkthrough

1. After loading reviewed code and accepting current compatibility, open a registered repository project. Commission documentation with a brief and supporting documents. Choose Codex and preview the next action. Verify the documentation specialist and read-only repository authority, then explicitly approve one invocation.
2. Read the draft reports. Approve independent documentation review separately. Select actionable findings if revision is required, approve revision and then another independent review. Accept and close through existing controls. Transferring a document remains a separate existing restricted action.
3. Open or register a context-only project, commission operational guidance and supply the intended outcome and relevant redacted observations. Preview Codex and verify context-only authority. Approve the guide invocation. Execute any external instructions yourself only under your own operational authority. Add observations and separately approve assistance or guide review as needed, then record closure.
4. CLI equivalents use `harness docs create PROJECT ACTIVITY --requirements BRIEF.md` or `harness ops create ...`. Use the same group's `readiness` command and `next PROJECT ACTIVITY --provider codex --preview`. Repeat without `--preview` to review and explicitly authorise a single invocation. Existing findings, notes/help/review and close commands retain their lifecycle gates.

## Acceptance criteria assessment

| Criterion | Assessment |
| --- | --- |
| 1. Native documentation through normal entry points | Implemented and verified through production dispatch, CLI and UI endpoint/worker paths with trusted fakes. |
| 2. Native operational guidance through normal entry points | Implemented and verified for repository-linked and context-only projects through the same mechanisms. |
| 3. Documentation creation, review and revision lifecycle | Verified draft, finding selection, revision, independent resolution and closure. |
| 4. Context-only and read-only authority | Configuration projections verified. Context resource grants and document source modifications are rejected. Genuine native confinement remains IR-04. |
| 5. Invalid native requests rejected | Workflow/stage/role/authority/directory mutations and approval replay rejected. Existing effective-policy checks remain exercised. |
| 6. Engineering, hygiene and clarification preserved | Focused existing approval/workflow/execution checks passed. HTTP hygiene delivery remains unverified here. |
| 7. Current documentation accurate | Current contradictions corrected, historical context retained and remaining acceptance obligations documented. |
| 8. Prototype helpers disposition | Both helpers and their exclusive tests removed after usage and production replacement investigation. External-consumer uncertainty recorded. |
| 9. Historical evidence and unrelated owner work | Baseline hashes preserved outside the authorised files. Git attribution unavailable. Running application left in place. |
| 10. Relevant automated validation | Three final focused runs passed as recorded. Full regression and HTTP hygiene verification remain pending independent review/normal-environment execution. |

No known material defect remains from IR-01–03 in the corrected paths. Corrective implementation is ready for independent review with the stated HTTP and Git limitations. Genuine operational readiness remains subject to IR-04 and the Manager's acceptance.
