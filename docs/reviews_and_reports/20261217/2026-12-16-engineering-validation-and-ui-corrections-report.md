# Engineering validation and UI corrections

Requested report date: 16 December 2026. Work and verification performed 17 December 2026.

## Result and scope

Implemented F01–F07 in the existing application/controller architecture. No genuine specialist invocation was initiated. The existing Factory Test activity remains at `implementation / awaiting`, with three recorded invocations, its independently reviewed plan, and protected `demo.py`. Its implementation has not been approved by this work.

The owner must load the updated application code, verify and explicitly accept current native compatibility, declare the already reviewed legacy command using the supported control, then inspect and approve one fresh implementation preview. No new planning invocation is required for that declaration. Detailed UI and CLI steps follow below.

## Confirmed causes and changes

| Finding | Confirmed cause | Correction |
| --- | --- | --- |
| F01 | `_request()` read `test_commands` only from project settings. Planner/reviewer structured results had no command fields, so a command discussed and approved in reports could not reach implementation approval. Neither interface offered an activity-specific command selection. | Added structured planner `proposed_test_commands` and reviewer `reviewed_test_commands`. Ready review requires exact equality with the proposal. Persisted proposals, reviewed report references and owner selections feed the existing invocation request, digest and native prompt. Approval previews prominently show the list, explicit empty state, provenance and report hashes. |
| F02 | `progress()` returned the current activity status as the latest execution status; the template used it in both execution labels. | Latest invocation lifecycle is projected from its recorded result, independently of `workflow_status` and `activity_stage`. Specialist and transport outcomes have separate fields/labels. No invocation yields no lifecycle status. History explicitly labels invocation completion/failure/interruption; dashboard/project tables identify their activity-stage column. |
| F03 | Conventional POST forms had no shared pending-state handling. Existing worker progress and controller lock did not provide immediate feedback for other server actions. | Shared vanilla-JavaScript enhancement captures original form data and submitter, announces an action-specific loading message, shows a reduced-motion-aware spinner, marks the form busy and disables submit controls, including external action-bar submitters. A per-form guard rejects duplicate submits. HTTP/connection failure leaves the original form and values in place, announces the error and restores prior control availability. The provider preference handler respects a pending submit. |
| F04 | Templates printed numeric evidence directly, polling printed raw elapsed values, and the independent browser clock used decimal seconds. | Shared server formatting and matching browser formatting show whole active seconds (`24s`, `1m 24s`), with one decimal place on completed durations. Event offsets and history use readable durations; recorded timestamps display seconds. Evidence precision is unchanged. |
| F05 | Missing usage went through the generic `known` filter and became Unknown. | Missing active token fields display Pending; missing terminal fields display Unavailable. Reported zero displays 0. No estimates or fabricated totals. |
| F06 | Invocation summaries and timeline templates interpolated Python dictionaries. | Named input, cached-input and output metrics replace primary dictionary presentation. Invocation metadata, complete request/evidence and timeline metrics remain expandable JSON/technical details. Execution events have separate numbered lines and formatted offsets. |
| F07 | `_complete()` hard-coded the old provider header. | New native reports receive `Codex output; owner acceptance required.` Existing reports are never relabelled. Internal provider identifiers remain unchanged. |

The result contract and specialist prompt carry the new fields without changing the existing workflow YAML, role files, policies or templates used in process hashing. The retained process baseline and plan binding therefore remain valid. Native schema validation requires the new planning/review fields for future native invocations; retained historical reports/results are read without migration.

## Validation authority and existing mechanisms reused

The command list is structured JSON data containing exact command strings. No Markdown extraction, report-command execution, new shell runner, isolation layer or dependency was added. Project command defaults are proposal context for planning; they do not automatically become execution authority. Planner/reviewer results can propose or assess commands but cannot invoke or approve their own proposals.

Planning and plan review receive proposals separately from the invocation's executable verification list. Later implementation, independent review, correction and acceptance requests can reuse reviewed commands. Each still passes its existing specialist contract and fresh explicit invocation approval. Reviewers retain read-only target authority; commands confer no write exception.

Owners can inspect the reviewed list, exclude commands or all validation, and record a reason using Local validation or the matching CLI operation. The original reviewed set remains visible in request provenance. Any exclusion is explicit owner input for later assurance. Adding or editing a command outside that set is rejected with instructions to replan and independently review the changed approach. Ready plan review cannot silently replace the proposal.

For legacy plans only, an owner can declare that an exact list was already assessed in the retained plan and independent review. This declaration explicitly relies on the owner's inspection, rather than claiming machine extraction or a new specialist review. It is unavailable as a way to replace structured reviewed proposals. Both immutable artifact records, hashes, reason and provenance are retained. The selection writes a new evidence record and event through the controller; it grants no execution approval and does not rewrite a report or reset the stage.

The existing controller guard, activity approval version, one-use UI tickets, request digest, immediate input reread, per-repository lock, native role permissions and repository entry/exit checks remain authoritative. Changing command selection invalidates old previews, even if a later selection returns to the same list. Approved request evidence binds the exact command list and provenance to one invocation. A later invocation needs another approval.

The native adapter still uses the existing disabled command networking, fixed filesystem/environment grants, Git preservation, target allowlist and specialist authority. `configuration.py`, `execution.py`, `isolation.py`, repository boundary code and compatibility assessor were not changed. There is no new per-command OS allowlist: approved validation remains an exact-input specialist instruction within existing native tool authority, just as file scope remains a checked engineering contract within directory permissions. Fake-executable tests establish controller authority and real disposable subprocess results, not proof that an arbitrary specialist obeys every instruction.

The existing nonblocking action lock, worker, cancellation, read-only progress polling and independent elapsed clock remain in place. Form enhancement submits once; it never retries, approves or advances workflow automatically. JavaScript is progressive enhancement over existing server-rendered forms and approval endpoints. Branding, navigation, document workspace and action bar remain intact.

## Files changed

- Application: `workflow.py`, `backends.py`, `cli.py`, `web.py`; small `validation.py` and `presentation.py` helpers; existing activity/preview/metric templates and `factory.js` / `factory.css`.
- Maintained verification: `tests/test_engineering_validation.py`, native fake result fixture/header assertion in `tests/test_execution.py`, browser timing/loading expectations in `tests/test_ui_refinement.py`, and standalone template-filter/column expectations in `tests/test_ui_documents.py`.
- Operator documentation: `docs/ui-onboarding.md` and this report.

## Verification

**Final maintained suite: 263 passed, no failures or skips, one existing Starlette/httpx deprecation warning, in 165.37 seconds.** Executed outside the restricted sandbox after its in-process HTTP hang was reproduced:

```bash
NODE_BINARY=/snap/node/current/bin/node python3 -m pytest -q
```

The command ran from `engineering-harness` using the existing virtual environment, under a 240-second development-runner limit. `NODE_BINARY` selects an already installed runtime directly; no runtime or dependency was installed. `python3 -m compileall -q src/engineering_harness` also passed. The final focused template/controller/browser-script checks passed 29 tests in 10.25 seconds before the complete rerun.

The focused regression set covers:

- Structured proposal transmission to independent review and exact implementation approval; refusal of a ready review that changes the proposed command list.
- No adoption of commands appearing only in Markdown; rejection of implementation-authored proposals, material unreviewed changes and misuse of the legacy route on structured plans.
- Approval refusal, stale selection digests, changes during approval, retained approved request/decision identity and one-use UI ticket consumption.
- Command reuse at subsequent review with a fresh approval, unchanged read-only/write specialist contracts, Git permissions and disabled command networking.
- A trusted fake native implementer actually running an approved `python3 -B -c "print(42)"` in a disposable target and reporting its actual exit/output. No Factory Test command was run in the real target.
- Legacy declaration through CLI/UI without another planning invocation, with byte preservation of prior reports, requirements revisions, run evidence, repository files and reviewed plan binding.
- Completed review versus awaiting implementation, failed invocation versus blocked workflow, no-invocation status, formatted durations, pending/missing/zero tokens and readable history.
- Browser-script DOM/timer fixtures for immediate feedback, disabled buttons, duplicate suppression, HTTP and connection failure recovery with retained input, provider preference interactions, elapsed ticks, polling recovery and terminal navigation.
- Existing maintained native-boundary, protected-owner-work, selected-correction, cancellation/recovery, HTTP session/origin/CSRF, stale/duplicate approval and complete workflow tests.

The initial sandbox suite blocked in the in-process HTTP client and was interrupted only in its own test runner. The same HTTP approval regression passed outside the sandbox (1 passed). A focused run then passed 103 tests with one legacy-header assertion needing the requested F07 update and one bubblewrap namespace test skipped in the restricted runner. An initial complete run outside the sandbox finished with 253 passed / 9 failed: the standalone template fixture lacked the new filters. Updating that fixture exposed its old column-label expectation, also updated. The final focused run passed 29 tests before the complete rerun. These intermediate failures are superseded by final results, not hidden.

No browser GUI walkthrough or genuine specialist behavior is claimed. Node fixtures execute the maintained browser script against local DOM/timer stubs; HTTP tests exercise the real local middleware and worker using disposable targets and trusted fakes. Native compatibility acceptance is deliberately left to the owner. An existing Starlette/httpx deprecation warning does not justify installing a dependency for this task.

## Preservation and compatibility

Read-only inspection confirmed the real activity's scope remains `numeric_stats.py`, `test_numeric_stats.py`, `README.md`; `demo.py` remains protected and outside that scope. The historical plan and independent review both contain `python3 -B -m unittest -v test_numeric_stats`.

Retained plan reference: `reports/pending-5/implementation-plan.md`, SHA-256 `ed51cd576c855ef8d1852ca95eb07c5baad49670640b08d5f25601b5d20c2fc8`.

Retained review reference: `reports/pending-7/plan-review.md`, SHA-256 `27494b086adb1bc2b9ae9b26b70254590c28e164c46759ef8664fb620f82b199`.

SHA-256 inventories taken during verification matched for all 34 real target files (including Git metadata) and all 100 private workspace files. The compatibility index, accepted assessment, activity state, protected work and all reports/evidence remained unchanged. No supported declaration has been recorded against the real activity by this development task.

**The native compatibility fingerprint changed.** The preserved accepted assessment `74a9515884d8402f9c2800dab442c8d1` has 38 successful checks and contract digest `ce4c2e158c23ac862db82523ac5515e33d5e9a40282a43767b2dfa545439c84b`. The new contract digest is `dcdaee05f8abfe7947237aed33e5fe89d079bd9ca64358d2df90076e7c40325a`. The existing fingerprint hashes `backends.py`, which necessarily changed for the structured response/prompt contract. Native permissions and the compatibility assessor did not change. Historical acceptance is preserved, but cannot authorise the changed transport contract. No acceptance or fingerprint bypass was performed.

## Exact owner steps to resume existing implementation

1. Arrange an owner-controlled reload of the application when appropriate, using the same workspace/process root. The current running application was not stopped, restarted, replaced or otherwise controlled by this work. A browser refresh alone does not load updated Python modules into that process.
2. In Settings, run **Verify installed Codex compatibility**. Review the current assessment, including `factory-test-write-profile`. Accept only a successful current assessment with an explicit reason and the existing `ACCEPT` confirmation. These are the existing compatibility controls, not a new workflow stage. Do not reuse the stale assessment or bypass a failed check.
3. Open the existing `factory-test / engineering / native-validation` activity. Confirm `implementation / awaiting`, the retained plan/review and protected `demo.py`. Do not create a replacement activity, replan, reconcile or edit storage to add the legacy command.
4. Expand **Local validation**. Inspect the cited implementation plan and independent plan review. Enter this JSON array:

   ```json
   ["python3 -B -m unittest -v test_numeric_stats"]
   ```

   Check the declaration that these exact commands were already assessed in the cited legacy reports. Enter a reason identifying that evidence, then **Save validation selection**. This records a proposal; it does not execute or approve implementation. Previous invocation previews become stale.
5. Select **Codex**, then **Preview next action**. Confirm implementation / implementer / scoped-write, the exact registered repository, the three reviewed engineering paths, protected `demo.py`, model/reasoning, native permissions and restrictions. The prominent local validation section must list exactly the unittest command and the owner-declared legacy provenance with both report hashes. Inspect any readiness error before proceeding.
6. Only when satisfied, enter `APPROVE` and choose **Approve and run once**. This authorises those exact inputs and validation commands for that invocation. Inspect its actual implementation report, results, usage and repository evidence. The next independent review remains a separate invocation requiring its own preview and approval.

CLI equivalent for steps 3–6, using the same workspace and process root as the application:

```bash
harness activity validation factory-test native-validation
# Copy the current validation-options digest from that output.
harness activity validation factory-test native-validation \
  --commands '["python3 -B -m unittest -v test_numeric_stats"]' \
  --digest CURRENT_VALIDATION_DIGEST \
  --legacy-reviewed \
  --reason 'Verified this exact command in the retained implementation plan and independent plan review'
harness activity next factory-test native-validation --provider codex --preview
harness activity next factory-test native-validation --provider codex
# Inspect the exact preview and type APPROVE only in the interactive prompt.
```

Add the usual global `--home` / `--process-root` arguments before `activity` when the running application uses nondefault locations. Compatibility parity is available through `harness settings codex-verify`, `codex-status` and interactive `codex-accept --assessment ID --reason REASON`.

## Remaining blockers and limits

The updated code is not loaded into the owner's running process by this task, and current owner compatibility verification/acceptance is required because the fingerprint changed. The real legacy declaration and invocation approval remain owner actions. No additional application-code blocker has been identified by the focused checks; final suite disposition is recorded in Verification. Genuine implementation correctness and actual unittest results remain unestablished until that separately approved invocation runs.

Protected `demo.py` is not a reason to discard owner work or replan: it remains outside reviewed scope, under the retained native preservation checks. No target file, historical activity record, acceptance record or process definition was changed. No dependencies were installed; no commit, push, merge, deployment, automatic retry or automatic progression occurred.
