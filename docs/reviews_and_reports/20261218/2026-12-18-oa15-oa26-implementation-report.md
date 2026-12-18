# OA-15 through OA-26 implementation report

Date: 18 December 2026. Status: implemented, uncommitted; final regression result recorded below. This is the implementation author's report, not independent review or Manager acceptance.

## Scope and controls

The changes extend the existing Harness controller, JSON state and immutable Markdown histories, approval tickets/digests, document importer, Markdown renderer, findings dispositions, repository snapshots and controlled local Git delivery. No new dependency, orchestration framework, automatic specialist invocation, progression, retry or Git delivery was introduced. Existing schema/controller enforcement of specialist outputs remains in place. New state fields are optional for older activities; no operational data migration or historical evidence rewriting was performed.

Development and validation used temporary workspaces and disposable repositories. No running Factory process was stopped, restarted or replaced. No operational acceptance workspace, activity, report, invocation evidence or target repository was changed. No authenticated specialist invocation, authentication change, push, merge, deployment or implementation-repository commit was performed. Fixture commits in temporary repositories are part of the authorised delivery tests. Source/template changes are in this development checkout; loading the completed controller remains a Manager operation.

The initial checkout was clean. All implementation changes remain uncommitted for subsequent independent review. The established native compatibility and process-baseline checks remain authoritative: changing process instructions can require the usual explicit process-baseline decision for existing activities. No such decision was applied to live activities here.

## OA-15 — Repository location

Cause: practical reports rendered specialist-supplied working-directory text; registered repository information was confined to technical details.

Implementation: Try it and Inspect it now display the registered repository prominently, with a read-only command field and Copy button. The command uses Python's POSIX `shlex.quote` against the registered profile, independently of specialist text. Context-only activities receive no repository command. Portable project documents and commands are unchanged.

Files: `src/engineering_harness/web.py`, `ui/templates/activity.html`, `ui/static/factory.js`, `ui/static/factory.css` (the UI paths are under `src/engineering_harness/`). Reuses the profile, current repository snapshot, existing report viewer and UI controls.

Validation: `test_practical_views_display_registered_quoted_repository` exercises both reports with a disposable path containing an apostrophe and spaces. Both rendered views contain the exact registered path and correctly quoted command. Guidance preview tests preserve context-only authority.

Decision/limit: shell quoting follows the Factory's existing Linux/POSIX execution environment; no Windows command format was added.

## OA-16 — Hierarchy, semantic colours and activity terminology

Cause: generic status text and shared engineering preparation sections obscured the next decision and misrepresented guidance prerequisites. Accepted activities shared a generic Closed label; local delivery was secondary.

Implementation: shared presentation now labels Manager action, clarification, failed/blocked execution, acceptance and delivery separately. Existing Nexus styling uses purple primary actions, blue execution/information, green success, amber attention and red failure, with text labels. Delivery and Git prerequisites have prominent primary links/buttons. Dashboard/project registers reuse the same status projection. Guidance approvals omit engineering plan assurance, Git preparation and engineering readiness sections. Documentation/guidance have activity-specific outcome text and revision messages. Independent review is recommended, with explicit Manager alternatives.

Files: `web.py`, `workflow.py`, `ui/templates/activity.html`, `manager_controls.html`, `preview.html`, `dashboard.html`, `macros.html`, `ui/static/factory.css`. Reuses existing action bar, panels, controls, status projection and responsive layout.

Validation: guidance preview assertions exclude irrelevant prerequisites and preserve context-only authority; terminal presentation tests cover activity/dashboard/project views; existing readiness, execution and JavaScript presentation regressions are retained. The final suite result below covers these checks.

Decision/limit: statuses remain presentation projections of existing workflow state; no persisted-state migration or wholesale design change. No separate pixel/screenshot review was performed.

## OA-17 — Editable initial request

Cause: creation immediately called the requirements sealing function and exposed only formal revision actions.

Implementation: new initial requests are marked editable drafts. The Manager can change the current brief, retain/remove current attachments and import additional attachments through the existing editor/importer. Draft saves retain prior numbered versions using existing revision storage, without a separate revision rationale, specialist approval or invocation. Saving increments the approval version. At the first authorised invocation, the requirements-sealed event identifies the exact revision, hash, invocation and approval digest; the request retains the approved attachment inputs. Authorised invocation decisions prevent subsequent initial editing, including after unsuccessful execution. Older uncommissioned records are eligible based on actual authorisation history.

Files: `workflow.py`, `web.py`, `ui/templates/manager_controls.html`. Reuses `_seal`, requirements history, attachment retention, approval-version checks and the exact invocation request record.

Validation: `test_initial_edit_invalidates_preview_and_seals_exact_attachments` checks corrected text, imported attachment text, retained original draft, changed digest, refused stale execution, exact approved request and refusal of initial editing after authorisation.

Decision/limit: drafts retain numbered storage revisions rather than overwriting earlier files. After first authorisation the established formal revision mechanism remains required.

## OA-18 — Owner-path adoption

Cause: specialist planning language referred broadly to pre-existing owner files, leaving ordinary committed baseline scope ambiguous.

Implementation: planner instructions, scope policy and native response contract explicitly distinguish committed baseline files from eligible uncommitted owner work. Committed files enter scope normally. Native planning schemas constrain adoption to the actual request's `owner_paths`; no eligible paths means an empty array. Existing controller rejection of ineligible adoption and protection of unrelated owner work is unchanged.

Files: `agents/planner.md`, `policies/scope.md`, `src/engineering_harness/backends.py`. Reuses existing owner-path calculation, structured schemas and `_check_result` enforcement.

Validation: schema tests accept committed-file scope with empty adoption, refuse committed-file adoption with no eligible owner paths, and permit only the supplied eligible dirty path. Existing native planning, protected-work, scope and delivery regressions remain enabled.

Decision/limit: the schema constrains eligibility; the existing plan acceptance and controller checks still decide authority. No expansion of adoption semantics.

## OA-19 — Contained document reading

Cause: the document article rendered the entire Markdown body directly in the activity page.

Implementation: the existing Markdown parser supplies top-level block boundaries for presentation-only pagination. Documents group around headings and an approximate 10,000-character target. Previous/Next links retain selected revision and comparison, with a current/total count. Title, revision selection, comparison, feedback and technical actions stay outside the contained reading area. Oversized blocks remain intact and scroll; tables and code retain their own overflow handling. Short documents stay single-page. Raw evidence retains its existing contained preformatted view.

Files: `web.py`, `ui/templates/activity.html`, `ui/static/factory.css`. Reuses MarkdownIt, server-rendered GET navigation and the existing viewer/comparison controls.

Validation: a long guide with multiple sections, an oversized fenced block and table is paginated at block boundaries; concatenated source pages equal the input exactly. UI tests show page 2 with Previous/Next controls and verify unchanged stored bytes and hash. Short-document behaviour is checked.

Decision/limit: this is a reading viewport, not print/PDF pagination. Single oversized blocks scroll rather than being split or rewritten.

## OA-20 — Editable proposed invocation

Cause: supported model/reasoning/time choices were available before preview, direction/validation lived elsewhere, and the approval experience lacked an amendment form.

Implementation: the approval page has Amend proposed invocation. It exposes supplemental invocation-specific instructions, additional retained Manager direction/context, the existing model catalogue, reasoning and supported time limits. Engineering command amendments use the existing validation-selection record with explicit Manager-amended/not-independently-reviewed provenance; previous independent command evidence is preserved. Supporting uploads use existing activity direction/attachment storage; existing project artefact selection and requirements/scope revision are linked. Regeneration supersedes the earlier ticket and binds all new inputs to a new digest. Fixed role instructions, policies, permissions and historical findings/evidence have no editing controls.

Files: `workflow.py`, `web.py`, `backends.py`, `ui/templates/preview.html`. Reuses backend selection overrides, validation selection, direction records, attachment importer, approval tickets and request digest revalidation.

Validation: amendment route tests invalidate the old ticket and inspect the executed fixture request for exact instruction, direction, reasoning and limit. Validation tests verify Manager-amended commands without altering the independent reviewed command set. Existing permission, scope, model, approval and configuration regressions remain enabled.

Decision/limit: model choices remain limited to the admitted catalogue. Additional Manager direction/context persists as activity input; supplemental instructions and execution overrides apply to the individual invocation. Material outcome/scope changes still use formal requirements/scope revision.

## OA-21 — Manager-authored document revisions

Cause: generated reports were readable, but the activity exposed no direct edit/save path.

Implementation: current tutorials, practical examples and guides in documentation/guidance activities offer Edit, Preview, Save revision and Cancel. Saving creates a new report path with Manager authorship, parent provenance and a document-edited event. It reopens the appropriate review stage and invalidates current acceptance/delivery preparation. Old specialist output, report histories and invocation evidence are retained. Independent assurance records bind document path and hash; an identical-content new revision cannot inherit the earlier revision's review. Historical/legacy assurance can be established from retained reviewed inputs. Review findings, closure decisions and evidence are excluded from editing.

Files: `workflow.py`, `web.py`, `ui/templates/activity.html`, new `ui/templates/edit.html`. Reuses Markdown editing/rendering, report storage, events, revision enumeration and comparison.

Validation: edit/preview/save/export route tests; original-byte preservation and parent authorship; reopening review and rejecting closure before current review; correct report chronology after subsequent specialist revision; rejection of review/closure/evidence filenames; exact assurance for legacy reports and identical-content Manager revisions. A blocked clarification cannot be resumed through document editing.

Decision/limit: editing is limited to current user deliverables, not arbitrary Markdown files, historical evidence or operational assistance exchanges. Previously delivered files remain historical delivery evidence; an edited revision requires fresh acceptance and delivery.

## OA-22 — Documentation delivery

Cause: accepted documentation had only a fixture-restricted transfer controller and no ordinary project delivery/commit experience.

Implementation: accepted documents may remain in Factory storage, be exported individually, or be selected for repository delivery with editable destination paths defaulting to `docs/`. Preview includes exact accepted revision paths/hashes, complete file contents and existing destination state. The existing transfer approval/controller now supports ordinary registered repositories. It permits new, nonignored Markdown files only, rejects protected/environment paths and unsafe/linked destinations, binds a full repository snapshot, uses no-follow directory-relative exclusive creation, journals application, and checks resulting paths/content and unchanged Git state. Partial/inconsistent application retains a pending inspection record and blocks further delivery. Accepted user documents alone are eligible; internal reviews, closure reports and evidence are excluded.

Local commit uses the existing `git_preview`/`git_action` controller and `accepted_commit`, with a separate explicit approval, exact path set, isolated index, branch/ref comparison and preservation of unrelated staged work. No AI invocation is involved. Per-document delivery status identifies the exact delivered revision/destination; acceptance and local commit are separate statuses.

Files: `workflow.py`, `repository.py`, `web.py`, `ui/templates/manager_controls.html`, `preview.html`, `activity.html`. Reuses existing transfer mapping, repository locks, snapshot/hash/path guards, journals and controlled Git implementation.

Validation: production-style nonfixture registration on a disposable repository; declined transfer makes no changes; approved copy preserves exact Factory bytes; stale commit approval fails; approved local commit contains only selected documentation and preserves unrelated staged owner content. Unsafe absolute/traversal/sensitive/existing/symlink destinations and repository drift are rejected. UI tests require preview, delivery authorisation and a separate commit proposal. Export requires accepted documentation. Pending copying blocks commit even when an earlier valid delivery exists.

Decision/limit: overwrites are deliberately refused. Managers can choose a new destination; controlled replacement of existing documentation is outside this bounded implementation. Exports are individual files, not a new packaging format. Interrupted copying fails closed for inspection; no automatic retry or rollback was added.

## OA-23 — Manager-led acceptance

Cause: plan review and direct guide acceptance supported Manager judgement, but other review gates required another specialist invocation.

Implementation: the existing plan-bypass preview/approval pattern now also supports eligible implementation review, final engineering review, documentation review and guide review. The Manager previews exact current inputs, supplies a rationale and explicitly approves skipping that independent review. Independent review remains recommended. Decisions, findings and past reviews remain intact; material finding dispositions are still mandatory. Repository/process/hash checks and pending recovery/Git restrictions remain enforced. Final activity closure remains separately explicit. Existing direct guide closure remains available following Manager review, with the independent guide review option recommended in the UI.

Files: `workflow.py`, `web.py`, `ui/templates/activity.html`, `manager_controls.html`, `preview.html`, `ui/static/factory.css`. Reuses preview digests, Manager rationales, ticket approval, findings dispositions, snapshot checks and closure.

Validation: documentation acceptance/edit/reacceptance needs only the original drafting invocation; engineering can pass both eligible review gates and close without commissioning review invocations. Undisposed findings and repository drift prevent bypass. Closure retains simulated-evidence limitations. Legacy/current independent assurance and skipped-review presentation are checked.

Decision/limit: an initial hygiene assessment cannot be skipped when there is no engineering deliverable to accept. Bypass records a Manager decision, never a verified correction, independent review or termination/compatibility acceptance.

## OA-24 — Explicit project knowledge reuse

Cause: project context and uploaded documents were available, but previous activity deliverables had no explicit reusable selector.

Implementation: awaiting activities can select relevant requirements, accepted guides/tutorials/examples and engineering assessment/plan/implementation/corrections reports from the same project. Selection pins source kind/activity, stored revision path and SHA-256. Requests verify retained bytes and include source-labelled document text through existing `input_documents`, binding it to prompt and approval. Later source revisions do not silently replace selections. Picker reads do not invoke state recovery or mutate other activities.

Files: `workflow.py`, `web.py`, `ui/templates/manager_controls.html`, `preview.html`. Reuses activity/report storage, document inputs, safe paths and exact request digest.

Validation: selected accepted documentation appears at its exact source revision; the digest changes after selection; changing the source guide leaves the selected historical input unchanged. Unknown/cross-project choice IDs are refused. Guidance retains `repo=None` and context-only authority. The maintained read-only GET regression continues to verify no interrupted-state mutation.

Decision/limit: explicit selection exposes current eligible source revisions and pins chosen history; no automatic history retrieval. Limits are sixteen choices and 600,000 bytes of selected text. Oversized selections are refused, not silently truncated. Internal execution/review/closure records are not offered as deliverables.

## OA-25 — Clarification and revision propagation

Established cause: `replan` stored its reason in the replan event and reset state, but `_request` supplied only context, direction, notes and feedback. There was no dedicated response action for specialist-originated clarification. A pre-correction regression reproduced the dropped revision instructions. An isolated archive of the original HEAD additionally reproduced the complete sequence: `needs-clarification` -> blocked -> Manager replan answer -> next preview. The original objective remained `Explain the CLI`, while context was `{}` and direction, notes and feedback were `[]`; the answer existed only in the event reason.

Implementation: blocked specialist clarification exposes its questions and Respond to clarification. Exact response text, timestamp, Manager provenance, originating invocation/stage and optional attachments are retained, included in direction, shown in preview and bound to approval. Requirements remain unchanged. The activity returns to the originating awaiting stage, requiring separate authorisation. Older blocked records can locate their last `needs-clarification` invocation. Clarification context does not invalidate already approved scope merely by being supplied.

Request revision / replan now records substantive instructions in direction for all applicable activity kinds. The UI distinguishes the decision reason from instructions. For compatible existing controller/CLI calls without the new argument, the existing replan reason is treated as substantive direction; callers may explicitly supply empty instructions for an administrative-only decision. Formal requirements revision continues to propagate through the requirements themselves. Guidance/documentation messages describe revision rather than engineering replanning.

Files: `workflow.py`, `web.py`, `ui/templates/activity.html`, `manager_controls.html`, existing direction preview in `preview.html`. Reuses direction/attachments, events, immutable invocation inputs, approval versions/digests and existing stages.

Validation: three activity types reproduce blocked clarification, preserve exact multiline answers and attached text, retain original requirements/reports, and assert that the separately authorised observing specialist actually receives the exact response. Replan propagation and administrative-versus-substantive inputs have separate regressions. Original failure reproduction made no live workspace changes.

Decision/limit: questions remain in the originating structured summary/reports; no new question-extraction AI invocation or schema framework. Earlier unanswered invocations remain historical evidence rather than being rewritten.

## OA-26 — Idempotent provenance

Cause: `_complete` unconditionally prepended a Factory marker to specialist content. A specialist returning the prior marked document therefore produced duplicates. The Markdown renderer disabled HTML, which safely escaped the comments into visible text instead of hiding them.

Implementation: known leading Factory markers are removed before adding exactly one current provider/Manager marker. Rendering suppresses exact internal marker lines outside literal fenced/indented code. Legitimate comments and code examples remain content. This normalises future report copies without rewriting any historical report or raw specialist result. Manager saves use the same body handling and a Manager marker.

Files: `documents.py`, `workflow.py`, `web.py`. Reuses existing report normalisation, MarkdownIt token maps and immutable raw `result.json` evidence.

Validation: the pre-correction duplicate-marker regression failed, then passes after normalisation. The test verifies both the normalised report and the original duplicate content still retained in `result.json`. Rendering hides internal markers while retaining a literal HTML example and a legitimate comment. Specialist revisions and Manager save/revision tests exercise the same idempotent path.

Decision/limit: only recognised Factory markers are normalised/hidden. Arbitrary comments or legitimate Markdown are not broadly removed or rewritten.

## Validation results and remaining boundaries

Maintained environment: existing `.venv`, `python -m pytest`, and installed Node via `NODE_BINARY=/snap/node/current/bin/node`. No packages were installed. A sandbox TestClient run stalled and was stopped, matching the documented environment limitation; HTTP/process/namespace regressions use approved execution outside that sandbox. No running Factory process was involved.

- Before correction: the two initial OA-25/OA-26 reproductions failed for missing direction and duplicate comments.
- Original-HEAD full clarification reproduction in a disposable archived checkout: reproduced the exact missing-input state described above.
- Integrated focused run: `NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q tests/test_oa15_26.py tests/test_ui_documents.py tests/test_manager_usability.py` — **47 passed in 36.86 seconds**.
- OA-specific checks after the final pending-state restrictions: `NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q tests/test_oa15_26.py` — **33 passed in 28.09 seconds**.
- First maintained full run during implementation: **380 passed, one existing warning in 352.36 seconds**, no skips.
- Subsequent full run before the last two guard regressions: **387 passed, one existing warning in 342.22 seconds**, no skips.
- Final maintained full run against completed changes: `NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q` — **389 passed, one existing warning in 366.38 seconds (6:06)**, no failures or skips. This run includes both final pending-state guard regressions.
- `git diff --check`: clean after removing an extra blank line. No remaining whitespace warnings.

The existing warning is Starlette's deprecation of its httpx-backed TestClient. No dependency change was made to suppress it. Security/approval, native configuration/compatibility, termination/recovery, protected work, scope, repository integrity, UI boundary, local execution and JavaScript regressions remain in the full suite.

The implementation intentionally retains bounded delivery, editing and selection restrictions described per item. No requested item was replaced with a speculative architecture or unsafe relaxation. Real model quality, a visual browser review and live operational acceptance are not claimed by deterministic fixture validation. Independent review, correction of demonstrated material defects and Manager acceptance remain subsequent activities.
