# Native response diagnostics and controlled recovery

Date: 16 December 2026. Scope: response diagnostics, planner contract consistency, and preparation for the owner's single additional read-only planning attempt for `factory-test / engineering / native-validation`.

## Result

Implemented bounded private failure diagnostics and a recovery allowance tied to the original failed request. The owner must restart the UI, verify and accept current compatibility, explicitly reconcile the repository, and then separately preview and approve the second planning invocation. No operational restart, reconciliation or genuine execution was performed during this work.

The original failure remains unexplained: its response bytes and underlying exception were discarded before this correction. The contract discrepancies below are confirmed, but cannot be identified as the cause of that original rejection.

## Diagnostic corrections

The native backend now separates response processing into `file-access`, `decoding`, `json-parsing`, `schema-validation` and `semantic-validation`. A failed response leaves these files under its existing private `evidence/runs/<run>/transport/` directory:

| File | Retained evidence |
| --- | --- |
| `response-diagnostics.json` | Expected final path; whether it existed; available byte length and SHA-256; retained length and truncation/hash coverage; failing phase; actual reason and exception type; affected field when known; JSON offset/line/column or UTF-8 byte position when applicable |
| `final-response.bin` | Exact available response bytes, bounded to the approved 4,000,000-byte output limit; retained even if UTF-8 decoding or JSON parsing fails |
| `native-diagnostics.json` | Last completed native agent-message text, its original byte length and truncation status; the last 65,536 stderr bytes, encoded as base64 with total and retained lengths |

If the output file is absent, its absence is recorded and no response copy is invented. Unsafe or inaccessible files are not followed to obtain a copy. For an oversized response, the copy/hash describe the retained prefix and explicitly identify truncation; ordinary complete responses have a complete-response hash. Agent-message text is bounded by the approved output limit; the capture does not retain commands, reasoning or general raw event payloads.

Both backend and controller cleanup preserve failed diagnostic copies. The backend retains response bytes until controller validation completes, so a later planner-specific rejection also preserves them. Accepted runs discard the transient raw response/message/stderr copies after saving their validated result and activity records. Failed controller validation does not publish an invalid native `result.json` into the normal evidence viewer.

The activity message now names the failing phase and a meaningful reason, and directs the owner to private invocation diagnostics. Reasons exposed in ordinary summaries do not include raw response excerpts or model-supplied unsafe paths. The actual detailed exception is available in the private diagnostic file.

Invocation evidence provides explicit download links for the three diagnostic filenames. Raw diagnostics are not embedded into activity HTML, document summaries, approved request summaries or subsequent specialist prompts. The download endpoint accepts only fixed filenames for recorded runs, validates the path, serves an attachment with `no-store` and `nosniff`, and enforces a 25,000,000-byte envelope bound to accommodate JSON escaping of the bounded message plus stderr. Diagnostic files use mode `0600` within the existing private transport directories.

## Response contract consistency

Focused comparison covered `agents/planner.md`, the native schema/prompt builder, general result validation and controller `_check_result` planning checks.

| Confirmed discrepancy | Correction |
| --- | --- |
| Planning validation forbids issuing reviewer findings or verifying resolutions, while the schema allowed populated arrays and planner instructions did not forbid them | Planner schema now sets `maxItems: 0` on `findings` and `resolved`. Instructions and prompt explicitly require both arrays to be empty and place risks/questions in the reports |
| Nonblank summary/report content and byte bounds were application rules without explicit planner guidance | Instructions/prompt now state nonblank content, both required reports, the 1,000,000-byte report bound and 4,000,000-byte response bound |
| Scope validation requires unique safe relative paths and rejects protected dirty files, environments and fixture identity; planner instructions only requested exact scope | Instructions/prompt now communicate these restrictions explicitly |
| The backend previously combined structural and semantic checks under one generic error | The generated schema vocabulary is validated explicitly before semantic checks, with field locations and separate failure phases |

Existing semantic checks remain. No prose acceptance, heuristic JSON extraction, finding conversion, schema bypass, source patch promotion or automatic correction of invalid output was introduced. The schema validator handles only the small vocabulary emitted by this application; no general schema framework or dependency was added. Blank/whitespace and UTF-8 byte bounds remain semantic checks because they are communicated directly and are not equivalent to JSON Schema character-length constraints.

Updating the planner role changes the process digest. The existing reconciliation/replan path adopts the current role/process baseline; no stored first-run request, sealed requirement or prior evidence was rewritten.

## Controlled second attempt

The production controller permits one additional native attempt only when all existing scope, repository, compatibility and approval checks pass, and:

- The activity is exactly `factory-test / engineering / native-validation`, stage planning, planner, read-only, with the canonical registered repository.
- There is exactly one prior nonsimulated run, `pending-1`, recorded as failed native planning with `invalid-response`.
- Its retained request digest is the actual original request: `2e8e5e7e5a8483c538d78dafc4132d69740df2b121d7e794ab46a41a601d28a8`.
- A successful explicit owner reconciliation record identifies that run, the same activity, complete cleanup and an owner reason. Reconciliation previews now include the run identity in their existing digest binding.
- The activity is awaiting planning and repository recovery is complete. Another invocation still requires its own current exact-input approval.

This is a fixed allowance for this failure, not a configurable or general retry facility. A second recorded attempt consumes it whether successful or failed. Replanning or reconciling again does not grant a third attempt. A successful second plan stops at plan review; native plan review, implementation, other activities and other genuine stages remain blocked. No retry launches automatically.

## Verification

Final focused regression result: **152 passed, 1 warning in 66.31 seconds; no skips**. The warning is the existing Starlette/httpx deprecation. Command from `engineering-harness` in the existing prepared environment:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest -q -p no:cacheprovider \
  tests/test_response_diagnostics.py tests/test_activation.py tests/test_execution.py \
  tests/test_compatibility.py tests/test_approvals.py tests/test_ui_documents.py \
  --basetemp=/tmp/n3-response-correction-final-tests --tb=short
```

The selected existing suite covers execution, production restricted activation, compatibility acceptance, exact approval and UI document behavior. New trusted offline fixtures cover missing/unsafe final files, invalid UTF-8, malformed JSON and JSON positions, schema and semantic failures, specific diagnostic reasons/fields, retained bytes/hash, controller cleanup preservation, private downloads and prompt exclusion, valid response handling, stderr truncation, and successful/failed second attempts. Recovery tests use disposable repositories and synthetic compatibility evidence; they bind the allowance to their fake original request without changing the production request binding.

Recovery tests also verify that unrelated failed requests remain ineligible after reconciliation; missing approval launches nothing; UI approval is explicit and tickets cannot be replayed; original failed-run files remain byte-for-byte unchanged; no third attempt is available after success or failure; later genuine stages stay blocked. Existing tests retain missing compatibility, stale approval, changed policy/source, repository reconciliation and one-use approval coverage.

The first sandboxed selection stalled in the existing in-process HTTP fixture and was interrupted through its isolated test session. Ordinary-host execution of the focused selection then completed with 148 passes and one failure: a maintained compatibility/UI test still expected the old single-attempt notice. Its assertion was updated to the authorised recovery wording; no validation or approval behavior was relaxed. The final rerun includes the additional failed-second-attempt and contract coverage.

No installed dependencies were changed. No actual Codex inference, native compatibility assessment, authenticated turn, current-activity preview/approval, or target test was performed by this work.

## Compatibility acceptance

The compatibility contract intentionally fingerprints `backends.py` and `execution.py`. Both changed, so the existing acceptance is legitimately stale. The compatibility checker and acceptance gate were left intact.

```text
Previous contract: cab2a8e58896b94c1a27c660ff744ac5a0469d12bcec77c3d06d254b26270e21
Current contract:  34a0c54b031953b245c6e11be55e4899ca1195c4e6913570487dfaa62a5f8369
Current status:    verification-required
Last accepted:     fcc3159db43d4ca38cd6a104a7ed3fb6
```

These are read-only metadata observations of the existing compatibility state. No new assessment or acceptance was recorded. The owner must obtain a successful assessment for the current contract and explicitly accept it. Any failed check must remain blocking; do not copy the previous acceptance or edit its digest.

## Preservation and operational boundary

The permanent requested operational instruction was added to `AGENTS.md`: engineering work does not authorise stopping/restarting existing applications or services; isolated test processes are permitted; required restarts must be reported for the owner to perform.

Final comparison confirmed: all 68 existing harness data files are byte-for-byte unchanged, with none added or deleted, including the complete original failed run, state, decisions and compatibility records. The registered target source and full Git snapshot exactly match the pre-correction snapshot (digest `9e4f603d93261552a666c3a3ec8f69eaa307956bf913e705a6e83b83eb929290`). No registered repository files or activity state were modified. Baselines include hashes of every file in `/home/mike/.local/share/n3-engineering-harness`, and a full read-only snapshot of `/home/mike/Desktop/apps/dev/factory-test`, including Git metadata. The Software Factory checkout's `.git` is empty in this environment, so application Git cleanliness cannot be claimed; changed application files are identified by before/after hashes instead.

Maintained changes are confined to `AGENTS.md`, planner instructions, backend/execution/controller/web response handling, two UI templates, the focused diagnostic tests and existing compatibility/UI wording assertion, README/onboarding, and this report. Test execution also regenerated the existing `execution.cpython-312.pyc` bytecode cache; it is not maintained application source. No source was reset, staged or committed. The existing UI and its processes were not stopped, restarted or otherwise operated on.

## Owner recovery procedure

1. **Restart the existing UI yourself** using your existing launch method, same data home, process root and loopback port. This is required to load the modified backend/controller/UI; no restart has been performed for you. Refresh the browser and discard any old preview tickets. If needed, the equivalent launch from `engineering-harness` in the prepared environment is:

   ```bash
   .venv/bin/python -B -m engineering_harness \
     --home /home/mike/.local/share/n3-engineering-harness \
     --process-root /home/mike/Desktop/apps/dev/N3-Software-Factory/engineering-harness \
     ui --port 8765
   ```

2. Open **Settings → Verify installed Codex compatibility**. These existing local diagnostics do not start a model turn. Review the resulting checks. Only if they pass, enter your reason and `ACCEPT` to accept that current assessment. Invocation approval is separate.
3. Open the existing `factory-test / engineering / native-validation` activity. Review original run `pending-1`, `changes.json`, `repository-after.json` and the investigation report. Choose **Preview repository reconciliation**. Confirm that repository/Git state is unchanged and that pre-existing untracked `demo.py` remains preserved. Review the current preview; provide an owner reason and its explicit approval to adopt the repository for replanning. Complete cleanup is already recorded; no process-stop statement or operational stop is required for this failure.
4. Once the activity is awaiting planning and recovery is complete, select **Restricted Codex**, retain inherited model/reasoning defaults unless deliberately changed, and choose **Preview next action**. Review the current planner instructions, empty findings/resolved requirement, two report names, read-only authority, repository, model/reasoning, limits and exact inputs. Enter `APPROVE` and choose **Approve and run once** only for this second planning action. Reconciliation alone never authorises it.
5. On success, inspect both planning reports and execution evidence. Stop at plan review; no later native stage is authorised. On failure, leave the activity blocked and download `response-diagnostics.json`, available `final-response.bin`, and `native-diagnostics.json` from **Invocation evidence**. Inspect the indicated phase/reason before considering any further correction. Do not retry; this allowance is consumed.

The first response cannot be recovered retrospectively. The corrected second attempt will either yield validated planning reports or retain the bounded evidence needed to diagnose a response failure. No successful genuine second invocation is claimed by this report.
