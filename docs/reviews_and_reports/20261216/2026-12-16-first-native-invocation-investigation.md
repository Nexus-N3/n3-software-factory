# First genuine native planning invocation — investigation

Date: 16 December 2026. Scope: investigation only of `factory-test / engineering / native-validation`, run `pending-1`.

## Finding and attribution

**The exact cause of the structured response rejection cannot be determined from the retained evidence.** The failure is conclusively located in the backend's final-file read, JSON parsing, or result validation block, after successful native transport. The application deliberately deleted the final response and discarded message bodies and raw streams. It retained only the generic error, losing the underlying exception. Consequently, this investigation cannot establish whether Codex generated an invalid response, failed to write the output file, or produced valid content that the application mishandled.

**Confirmed application defect: failed-response diagnostic evidence is destroyed before it can be inspected.** This prevents attributing this first failure or recovering its planning content from the retained invocation records. This is a diagnosis of the evidence loss, not proof that the original rejection was incorrect.

No evidence warrants reopening authentication, architecture, compatibility management, native permissions, or supervision. No response contract was weakened, source correction made, activity reconciled, or further invocation authorised or performed.

## Evidence identity and execution

Evidence root, abbreviated `RUN` below:

```text
/home/mike/.local/share/n3-engineering-harness/projects/factory-test/activities/native-validation/evidence/runs/pending-1
```

The activity records approval/run start at `2026-12-16T12:31:41Z` and failure at `2026-12-16T12:32:35Z`. The request is planning / planner / read-only, targeting `/home/mike/Desktop/apps/dev/factory-test`; expected reports are `assessment.md` and `implementation-plan.md`. The retained executable identity is Codex `0.177.4`; requested model is `gpt-6.1-sol`, reasoning `medium`. Reported model and reasoning are null, so actual reported selection is unknown.

| Record | Confirmed observation |
| --- | --- |
| `RUN/transport/transport.json` and `progress.json` | `transport-completed`, exit 0, cleanup complete, 51.479 seconds |
| `RUN/execution.json` | Same execution measurements, but backend outcome changed to `invalid-response` |
| Usage | Input 33,473; cached input 22,076; output 2,102 tokens |
| Streams | Stdout 11,623 bytes; stderr 453 bytes; bodies absent |
| Events | `thread.started`, `turn.started`, two completed agent-message items, two command-execution start/completion pairs, `turn.completed` |
| Final agent-message event | 51.460 seconds; terminal event at 51.463 seconds; text absent |
| `RUN/outcome.json` | Controller `provider-or-transport`; engineering null; transport `invalid-response` |
| `RUN/failure.txt` | Only `Invalid or missing Codex structured response` |
| Activity state | Planning, blocked, `reconciliation_required: true`, active run `pending-1`, no accepted artifacts |

The controller's overall 54.210 seconds includes work around native execution and is distinct from the 51.479-second native measurement. Exit 0 and `turn.completed` establish transport completion, not valid structured output. An `agent_message` event and token count do not establish that its text was JSON or contained complete planning reports. Stderr byte count alone does not establish an error.

## Expected response and actual response characteristics

`RUN/transport/schema.json` is present and structurally equals the approved `request.json.execution.output_schema`. It requires exactly these top-level fields, with no extras:

| Field | Expected value |
| --- | --- |
| `outcome` | `completed` or `needs-clarification` |
| `artifacts` | Object with exactly `assessment.md` and `implementation-plan.md`, both strings |
| `findings` | Array of finding objects, each requiring `id`, `kind`, `evidence`, `impact`, `recommendation`, `paths`; no extra properties |
| `resolved` | Array of strings |
| `summary` | String |
| `scope` | Array of strings |

Finding kinds are `blocker`, `regression`, `risk`, `limitation`, `optional`, or `unrelated`. Application validation additionally requires a nonblank summary; nonblank report strings of at most 1,000,000 bytes each; a bounded overall result; valid, unique relative file paths; and valid finding identifiers/content. Planning cannot issue findings or verify resolutions, so both arrays must be empty for this request. These semantic requirements are stricter than the supplied JSON Schema. A schema-valid response can therefore still fail application validation. This is a possible failure mechanism, not evidence that it happened here.

Answers about the actual response:

1. **Did Codex produce the expected structured response? Unknown.** A completed agent message is recorded, but neither its body nor the final file survives.
2. **Was it valid JSON? Unknown.** No response bytes survive for parsing.
3. **Did it satisfy the expected schema? Unknown.** The expected schema survives; the instance does not.
4. **Did the application correctly locate, read and interpret it? Only the configured path correspondence is confirmed.** Successful file creation/read/interpretation is not recorded.
5. **What precise condition rejected it?** One of the caught failures in the backend block described below occurred; its specific exception is missing. It is not possible to narrow this honestly to a particular JSON field, syntax error, or file error.

No retained response byte length, hash, file metadata, JSON parse result, schema violation, or semantic validation reason exists. Stdout length must not be presented as final-response length.

## Output location, lifecycle and rejection logic

The inspected source is under `engineering-harness/src/engineering_harness/`.

1. [backends.py](../../src/engineering_harness/backends.py:103) derives `schema.json` and `final.json` from the approved transport directory, rejects an already-existing final file, writes the schema, and passes both paths to argument construction. The retained approved transport path equals `RUN/transport`.
2. [configuration.py](../../src/engineering_harness/configuration.py:210) supplies `--output-schema RUN/transport/schema.json`, `--output-last-message RUN/transport/final.json`, `--json`, and `--ephemeral`. The exact transient `job.json` containing argv was deleted by supervision cleanup; the path/flag relationship is established from the request and current source, not a retained raw command line.
3. After successful supervision and reported-configuration checks, [backends.py](../../src/engineering_harness/backends.py:128) calls `safe_path`, reads UTF-8 final text with a 4,000,000-byte bound, parses strict JSON, requires exactly the schema's top-level required fields, checks a nonblank summary, attaches trusted usage, and calls `validate_result`.
4. Any `OSError`, `ValueError`, or `HarnessError` in that block changes the execution outcome to `invalid-response` and raises the observed generic message. Strict JSON rejects duplicate keys, non-finite constants, malformed JSON and excessive nesting. Path/read failures and semantic validation failures receive the same generic message.
5. The backend's `finally` block unconditionally unlinks `final.json`, including on rejection. [workflow.py](../../src/engineering_harness/workflow.py:601) also unlinks it after repository observation. Its present absence does **not** prove Codex never created it.
6. [execution.py](../../src/engineering_harness/execution.py:154) deliberately projects events to type/time/item type, excluding message text, commands, reasoning, payloads and error strings. Stdout is parsed in memory; stderr is reduced to temporary classification hints. Neither raw stream is saved.
7. [workflow.py](../../src/engineering_harness/workflow.py:544) records `str(exc)`, not the chained underlying cause. [web.py](../../src/engineering_harness/web.py:540) also catches the error as text, without logging its traceback. Thus exception chaining in memory did not produce durable diagnostic detail.

The observed generic message plus `execution.json: invalid-response` identifies the backend read/parse/validate exception handler. A downstream controller specialist-contract rejection would have a different message. For example, planning scope overlapping protected `demo.py` is checked later in `_check_result`; that later check does not explain this specific error.

## Missing evidence and content recovery

The activity directory was enumerated, including hidden/scratch entries. There is no `final.json`, raw stdout/stderr, response copy, `result.json`, or planning report. Scratch contains only a zero-byte synthetic-mount lock. Searches under the harness data root found no final/stream/log copy for this invocation; other activities' result files are unrelated. The known prior UI log `/tmp/n3-restricted-factory-ui.log` contains only server lifecycle messages and no failure traceback.

Missing evidence and why:

| Evidence | Retention failure |
| --- | --- |
| Final response bytes and file existence/metadata at validation time | Final file deleted unconditionally; no diagnostic copy or metadata recorded |
| Final agent-message body | Explicitly discarded by event projection |
| Native stdout and stderr bodies | Consumed in memory; only byte counts and projected events persisted |
| Specific read/parse/validation exception | Wrapped as generic error; durable records and UI worker keep only its outer text |
| Actual argv/job record | `job.json` deleted in `supervise()` cleanup; request retains inputs used to reconstruct argv |
| Accepted result/planning reports | Backend raised before controller could write `result.json` or publish reports |

The CLI invocation is ephemeral; this investigation did not inspect credentials or unrelated private Codex sessions, and does not assume an independent session transcript exists. Planning content cannot be recovered from the inspected retained records. Only an independently preserved external copy could change that conclusion. Reconstructing a plan from the brief would create new content, not recover this response.

## Repository state verification

The following comparisons were performed using the existing read-only `direct_snapshot()` helper with bytecode writing disabled. No workflow state methods, reconciliation operations, native Codex process, or tests were invoked.

```text
request.repository_before == request.activity_baseline
                          == repository-after.json
                          == fresh direct_snapshot(factory-test)

digest: 9e4f603d93261552a666c3a3ec8f69eaa307956bf913e705a6e83b83eb929290
HEAD:   f421fa6af8633ec7f7a09e23e908cd963786e37f
branch: main
dirty:  ["demo.py"]
```

Equality includes source hashes/modes/sizes, repository identity, index, refs, objects, configuration, logs and other inspected Git metadata. `changes.json` independently records empty invocation and cumulative changes, `git_unchanged: true`, and no owner inputs. `cumulative.diff` is zero bytes. That diff alone would not prove preservation of untracked files; full snapshot equality does. `demo.py` is pre-existing, untracked, protected work, preserved at 45 bytes with SHA-256 `4e290e95e8cb76c15761c4b3615312a84b219a67ac06ab68677e967c5b1c14d7`.

**Registered repository source and Git state remained unchanged across the invocation and at inspection.** Reconciliation is required because the controller conservatively blocks failed native attempts after a process has started, not because these records show repository drift.

The Software Factory source checkout's own Git state cannot be verified against a commit in this supplied environment: the workspace `.git` directory is empty and `git status` reports that it is not a repository. No Git baseline for the application is claimed. Application files and harness data were hashed before report creation and compared afterwards; only this report was added to the application tree, and the harness data remained byte-for-byte unchanged. No application source was edited.

## Smallest appropriate correction — proposed only

First correct the demonstrated diagnostic loss in the existing response path. Before any deletion, retain a bounded private response copy on validation failure, with file existence, byte length, SHA-256, expected/actual path, read status, and a stable failure phase/reason. Persist JSON error line/column or a validation field path when available. Preserve the expected schema and link the diagnostic record to the approved request and execution evidence. Keep diagnostic content out of ordinary UI summaries and specialist context.

Ensure both backend cleanup and controller observation preserve failed diagnostic evidence. Retain the final agent-message text, or a bounded copy of the JSONL stream, so a failed final-file write can be distinguished from absent generation. Retain bounded stderr for output-write warnings; raw command/reasoning payload retention is not necessary to resolve this demonstrated gap. Apply existing private evidence permissions and content bounds. Tests for a later correction should cover missing/unreadable final output, malformed JSON, schema/semantic rejection, and preservation through both cleanup paths using trusted offline fixtures.

Do not change acceptance behavior until an actual rejected response and its reason can be inspected. In particular, do not accept prose, extract JSON heuristically, bypass semantic validation, or promote stdout text as an accepted result. A targeted generation/handling correction may subsequently be justified; the present evidence does not identify one. No new dependency or broader redesign is needed for diagnostic retention.

Any approved source correction will require the owner to restart the running UI to load it. No restart was performed or requested during this investigation.

## Proposed recovery for the existing activity — no actions taken

1. Preserve `pending-1` and its failure, request, schema, execution and repository evidence. Keep the activity blocked while diagnostic retention is corrected and reviewed under separate authority.
2. The owner can later inspect the existing reconciliation preview, confirm unchanged repository state and preserved `demo.py`, and explicitly reconcile with a reason recording the failed structured response. Existing cleanup evidence is complete; no process-stop action is justified by this failure record.
3. Existing reconciliation adopts the observed state and replans; it does not recover the deleted reports, validate the failed result, or grant another model invocation. Do not edit state by hand, clear the recorded run, invent reports, or advance to plan review.
4. The restricted provider explicitly rejects further native attempts once a nonsimulated run is recorded (`workflow.py` request guard). Recovery therefore cannot consist of simply pressing Run again. Any renewed planning execution needs separate owner authorisation and an appropriately reviewed, narrowly scoped retry allowance, retaining the original run and all existing approval and response checks. This report grants neither.

Stop here. No source correction, operational action, registered-repository write, activity mutation, reconciliation, dependency installation, commit, or further model turn was performed.
