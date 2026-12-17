# Protected owner work and UI refinement

16 December 2026

## Result and scope

Unrelated protected owner work no longer independently blocks native implementation or correction. Scope overlap, repository drift, exact-input approval, independent review, selected corrections, compatibility and target write-profile acceptance remain mandatory. The accepted repository-directory native write architecture is unchanged.

The requested UI refinements are implemented without replacing the action bar, workflow, approval controller or monitoring mechanism. The running application was not stopped, restarted, terminated or replaced. **The owner must restart/reload the application process to load the Python changes; a browser refresh alone is insufficient.**

No genuine specialist or native diagnostic invocation was initiated. The existing Factory Test repository, activity, requirements, planning reports, protection records and invocation evidence were not modified. The potential test dependency on `demo.py` remains for the independent plan reviewer.

## Protected work, preservation and attribution

The change in `workflow.py` removes the separate blanket refusal of a native write whenever `state.protected` is nonempty. It retains the existing checks and state:

| Condition | Result |
| --- | --- |
| Clean working tree | Existing approval and engineering controls apply |
| Pre-existing owner paths outside approved scope | Invocation may proceed when all other gates pass; owner paths remain protected |
| Approved scope overlaps protected owner paths | Block before launch pending an explicit owner decision |
| Earlier activity-produced changes | Retain activity attribution and use the recorded post-stage snapshot for continuation |
| Unexpected change between invocations | Block and require the existing reconciliation procedure |
| Observed protected owner modification, recreation or deletion during invocation | Reject the result, retain source and evidence, require owner recovery |

The original activity baseline and protected-path list are not replaced with the latest working tree. Each native invocation is compared against its approved entry snapshot; cumulative changes are compared with the preserved native activity baseline. Existing owner inputs and their reconciliation provenance remain attached to evidence. Staged owner state is preserved through the unchanged index/Git metadata checks. Missing tracked files remain protected against recreation.

No automatic stash, restore, reset, deletion, staging, commit or rollback was added. A rejected invocation leaves observed changes available for owner inspection. The UI now labels repository diffs against HEAD as potentially including pre-existing owner work; `changes.json` remains the source for invocation deltas, cumulative changes and recorded owner inputs. Existing evidence files were not rewritten.

**Protection boundary:** native write authority grants the repository directory. The engineering file scope and protected owner paths are instructions with post-execution preservation verification, not OS-enforced per-file restrictions. Entry/exit snapshots cannot establish whether a file was transiently modified and restored before observation. This distinction is explicit in the native invocation restrictions shown for approval. Git/environment/native tool controls and native write-profile compatibility remain unchanged.

## Factory Test scenario

A disposable fixture reproduced untracked protected `demo.py` with proposed scope `numeric_stats.py`, `test_numeric_stats.py`, `README.md`. It proceeded through planning, plan review, implementation, independent review, selected correction and acceptance review with separate approvals. `demo.py` and its protection record remained unchanged and absent from agent-produced change deltas. Only the acceptance reviewer resolved the selected finding.

This establishes controller/transport eligibility and preservation behaviour using a trusted fake executable. It does not claim genuine implementation, test dependency correctness, native OS enforcement or target write-profile acceptance. The actual existing activity remains awaiting independent plan review with its accepted planning documents intact.

## UI corrections

- **Terminology:** primary provider labels use Codex, with `LOCAL · CODEX` reflecting the selected provider. Readiness uses Codex compatibility. Compatibility awaiting acceptance is displayed as Awaiting approval. Internal provider, status, action and evidence identifiers are unchanged.
- **Repository confirmation:** recovery offers Review repository state, then Confirm repository state and resume planning. It still performs the existing explicitly approved reconciliation and replan. Empty observed/cumulative changes are stated explicitly; no nonexistent owner changes are attributed. Unknown attribution remains unknown.
- **Approval:** a centred, responsive container has a 950-pixel maximum width. The engineering objective uses the existing safe Markdown renderer. Model/reasoning provenance reads Factory default, Specialist default or This invocation. Action, authority, scope, protected paths, outputs and restrictions remain prominent; exact inputs and the digest are expandable. Ticket consumption, request binding and explicit approval are unchanged.
- **Provider preference:** the activity remembers selection in browser local storage. Refresh, return and preview cancellation preserve it. An unavailable Codex selection remains selected, explains the blocker and owner action, and disables preview until resolved or the owner explicitly chooses another provider. There is no automatic simulation fallback. If browser storage is unavailable, the server uses the last recorded invocation's provider. Preferences confer no execution authority.
- **Current versus historical failure:** a successfully started invocation records a new running message. Transient UI errors are associated with their invocation identity and cease to appear as the current error after another invocation starts, including through the shared controller. Historical failures, diagnostics and reports remain untouched and accessible.
- **Documents:** repository assessment, implementation plan, plan review and later specialist reports remain separate, accessible documents with revision history. The existing document navigation and action bar design are retained.
- **Settings:** version, compatibility status, latest assessment summary, last owner acceptance and required action are prominent. Individual checks, full assessment evidence and limitations are collapsed by default. Verification and acceptance behaviour did not change.
- **Execution:** readable fields show specialist/status, requested and reported actual model/reasoning, start/completion times, elapsed seconds, input/cached input/output tokens, events, outcome, failure reason and repository change summary. Zero tokens remain zero; absent data remains unknown. Raw metadata and diagnostic downloads remain in technical details. Existing same-origin polling, request timeout/retry, independent elapsed clock, cancellation and terminal navigation are preserved.
- **Action lock:** contention explains that the application is processing another action and offers a manual return/retry path. A known current UI invocation is identified by its recorded project/activity; an unknown lock holder is not invented. The nonblocking exclusive lock and approval requirements remain intact; no execution retry is scheduled.
- **Favicon:** a square SVG embeds the original Nexus N3 PNG bytes unchanged, centred with padding and `xMidYMid meet`. The bitmap is neither stretched nor redesigned. Existing branding, colours and typography remain.

## Actual verification

All specialist execution tests used trusted fake executables and disposable repositories. Fixture Git setup used local synthetic repositories only. No target test or genuine specialist was run.

The supported comprehensive regression command is:

```bash
NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -B -m pytest -q \
  -p no:cacheprovider --ignore=tests/test_ui.py \
  -k 'not test_activation_http_approval_boundary_fake_only' \
  --basetemp=/tmp/protected-ui-final --tb=short
```

**Result: 215 passed, 1 skipped, 1 deselected in 151.60 seconds; exit 0.** The skip is the existing offline Bubblewrap boundary probe, which cannot create a NETLINK_ROUTE socket in this runner. The deselected test is the activation HTTP test; ten additional HTTP tests are excluded by the explicit module selection above. This is not a claim of full boundary or HTTP acceptance.

Focused verification also passed:

| Verification | Actual result |
| --- | --- |
| UI/activation/repository/compatibility selection | 122 passed, 1 deselected in 43.95 s |
| Final readable metrics, polling lifecycle, provider preference, recovery wording and current-status selection | 6 passed, 48 deselected in 2.49 s |
| Updated readiness/recovery labels, reconciled owner input and stale-current-error regressions | 4 passed, 73 deselected in 6.12 s |
| Factory Test fixture after tightening fixture-only Git environment | 1 passed, 9 deselected in 4.20 s |
| Favicon original-byte embedding, square geometry and proportional layout | Maintained automated check passed |

Coverage includes unrelated modified tracked files, untracked files, staged changes, unstaged/staged deletions, protected overlap, continuation across stages, preserved index/Git state, rejected protected modification/deletion/recreation, unexpected drift, retained owner inputs and native write-readiness enforcement. The Factory Test correction cycle uses the production dispatcher with a trusted fake. UI tests cover Markdown, provenance, centred/responsive CSS structure, provider persistence and unavailability, settings disclosure, repository confirmation wording, current versus historical failures, readable metrics/unknown values, live fake-event polling under the lock, cancellation/cleanup, retry recovery and terminal navigation.

An intermediate comprehensive selection had 213 passes, the same skip and two failures asserting retired UI wording. Those expectations were updated to the requested labels; the affected checks and final comprehensive selection pass. Logs are retained rather than overwritten.

### Visual and environment limits

The favicon SVG was actually rendered through the installed Rsvg/Cairo tools at **16, 32 and 48 pixels** and visually inspected at normal sizes. Alpha bounds were respectively `(1,5,15,12)`, `(2,9,30,23)` and `(3,14,45,34)`, centred within one pixel. The embedded original image and proportional SVG transform were verified. Rendered evidence is `/tmp/protected-ui-favicon/normal-sizes.png` with separate size PNGs; the reproduction script is `/tmp/protected-ui-favicon-render.py`. This verifies the asset rendering, not the browser toolbar itself. No dependency was installed or added to the application/test requirements.

Full-page browser visual verification could not run: an isolated, temporary-profile Chrome `about:blank` probe exited 133 during Crashpad startup with `setsockopt: Operation not permitted`. Host settings and existing application processes were not changed to work around it. Approval centring and responsive behaviour have structural/template/CSS regression coverage, but desktop/mobile browser layout and toolbar appearance still need owner observation after reload.

The existing activation HTTP test was attempted with a 25-second bound and timed out, exit 124. The owner's reported complete local-suite pass is acknowledged; this restricted runner independently establishes only the passing selection above. HTTP tests remain maintained and should be rerun in the owner's ordinary terminal with `python -m pytest`. No client, dependency, security control or server was replaced to avoid the limitation.

## Compatibility and remaining write readiness

The native builder, compatibility assessor and native transport were not changed. The compatibility fingerprint remains:

```text
ef5e9663b6d95d8d3aa11e9b9acaa8427bd550fafb81e2acf31ccf8332b29be9
```

Metadata-only inspection detects Codex **0.177.4** and reports **verification-required**, as before this refinement. This change does not itself invalidate the fingerprint or accept an assessment. Existing acceptance history/index is unchanged. Current successful compatibility assessment and explicit owner acceptance, including the target-specific native write-profile evidence, remain prerequisites. Outstanding native authority verification has not been bypassed or claimed complete. The unrelated `demo.py` owner file no longer adds a separate blanket write prohibition.

## Preservation and evidence

Before/after SHA-256 inventories match for **all 34 target repository files**, including Git metadata, and **all 86 private workspace files**. No files were added or removed in those locations. The original failed invocation, owner reconciliation, accepted successful planning, requirements, reports, protected-path record and existing activity state remain unchanged. Current process definitions and engineering document inputs were not revised.

Development evidence remains in `/tmp/protected-ui-preservation-before.json`, `/tmp/protected-ui-preservation-after.json`, `/tmp/protected-ui-final.log`, `/tmp/protected-ui-regression.log`, `/tmp/protected-work-focused.log`, `/tmp/protected-ui-refined.log`, `/tmp/protected-ui-final-focused.log`, `/tmp/protected-ui-final-corrections.log`, `/tmp/protected-ui-final-factory.log`, `/tmp/protected-ui-http.log` and `/tmp/protected-ui-chrome-probe.log`. Earlier activity/report evidence was preserved.

Only application source, static/template assets, maintained tests and current onboarding/report documentation were changed. No installed dependencies, genuine invocation, authentication, registered-repository edit, activity-record edit, source/target Git mutation, commit, push, merge, PR or deployment occurred. Maintained tests constructed only disposable local fixture repositories. No owner-controlled application process was stopped or replaced.

## Continuing the existing independent plan review

1. The owner restarts/reloads the existing UI application process with its existing workspace, process root and loopback configuration. Start with a fresh page and preview; browser refresh alone cannot load the Python changes. This work does not perform that restart.
2. In the normal owner environment, run `python -m pytest`, inspect the approval page at desktop and narrow widths, and check the favicon in the browser toolbar. Review any environment-dependent failures rather than treating skips as acceptance.
3. In Settings, verify installed Codex compatibility and explicitly approve only a successful current assessment. Inspect the target write-profile check and any outstanding native authority failure. Leave genuine execution gated if verification fails.
4. Return to the existing `factory-test / engineering / native-validation` activity. Select **Codex** and preview the **plan-reviewer / read-only** invocation. Its retained assessment and implementation plan must be present in Documents and exact inputs; the expected output is `plan-review.md`. Do not replace the activity, replan merely for this update, alter `demo.py`, or rewrite its protection record.
5. Review the exact inputs, authority and restrictions, then separately type `APPROVE` and run once when satisfied. The plan reviewer must address any dependency on `demo.py`; this development task did not resolve it.
6. Review the plan review and disposition findings normally. If it is ready, implementation needs a new preview and approval of its actual file scope. Unrelated protected `demo.py` can remain as it is. Any protected-path overlap, unexpected drift or unmet native write-readiness requirement remains blocking. Corrections require selected findings and another explicit invocation approval; closure remains owner-controlled.

No further stage-specific application changes are required by the owner-work scenario. Native readiness and the uncompleted browser/HTTP observations remain explicit acceptance requirements.
