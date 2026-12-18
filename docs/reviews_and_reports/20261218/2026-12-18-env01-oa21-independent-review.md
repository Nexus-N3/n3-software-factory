# Independent review — ENV-01 and OA-21

Date: 18 December 2026. Baseline: `91239a0de176e00ba7763505edf8493bd75f605b` on `main`.

## 1. Executive conclusion

**Beyond the Interface Activity 01 can safely resume using its existing independently reviewed implementation plan, after the operational prerequisites in section 10.** No blocking defect, material regression or additional material risk requiring a Manager decision was demonstrated in the reviewed changes. ENV-01 provides a secure, practical human provisioning and continuation path; OA-21 provides ordinary plan editing without inference.

Restricted Chrome execution is an unavailable verification capability, not a blocking application defect. The explicit Manager decision permits browser checks outside specialist execution and retains human product acceptance. One non-blocking documentation correction is recommended below. This review does not accept the unbuilt Beyond the Interface product or claim its checks have passed.

## 2. Reviewed implementation scope

Inspected the cumulative working-tree diff against HEAD, which equals the stated baseline: all 17 modified tracked files, plus the untracked implementation report. This includes configuration, compatibility, workflow, backend context, CLI, web routes, the five changed templates, JavaScript, four changed test files and onboarding. Read the primary report and relevant supporting OA-15–26/UI correction material; traced relevant existing snapshot, validation, approval, finding and human-observation mechanisms.

Read, without invoking the operational controller, the existing Beyond the Interface project/activity records, project context, retained implementation plan and independent plan review. Independently checked report hashes, the plan binding against current context, current process digest and repository snapshots. Activity `publication-platform-foundation` remains `implementation / awaiting`, with only planning and plan-review runs, no implementation authorisation, no outstanding findings, intact plan/review hashes, a valid plan binding, a matching process baseline and matching expected ordinary/native repository snapshots. The reviewed scope already includes `package.json`, `package-lock.json`, `.gitignore` and bounded test/script directories. There is no demonstrated need to edit this plan or repeat planning/review merely to provision dependencies.

## 3. ENV-01 assessment

The implementation reuses project profiles and native permission construction. Configuration is bounded and project-specific: canonical existing search directories, narrow read grants, fixed path-valued variables, diagnostic executable names and exact provisioning file paths. It introduces neither unrestricted environment inheritance nor a package-manager execution service. Python and Node use the same mechanism; the small existing `.venv`/`venv`/`node_modules` protections remain appropriate.

`configuration.py:137–235` validates resource locations and identities; `workflow.py:212–254` additionally excludes the Factory workspace, process root and registered repositories. Executable diagnostic targets must resolve within approved resources or system runtime roots. Selected executable contents, installation markers, resource metadata and configuration revision enter invocation bindings. Diagnostics distinguish host discovery from actual restricted startup, retain digest-checked evidence and become historical when bound inputs change (`compatibility.py:604–675`). They call native `sandbox`, not an inference endpoint. Passing `--version` is explicitly narrower than package completeness or browser acceptance.

Human provisioning is practical for an initially empty application: an approved implementation can create manifests and ignore rules, stop for clarification, then continue after a human installs dependencies. Initial `npm install` can create the lockfile; subsequent `npm ci` remains a human installation operation. Exact human-generated source files must already be in reviewed scope. This avoids requiring a lockfile before any authorised implementation can create its manifest.

`workflow.py:257–308` binds continuation to the current stage, approval version, exact observed source, Git/repository identity and environment. It rejects unlisted/out-of-scope/protected source changes, Git drift and pending reconciliation; a blocked activity must have specialist clarification. Approval records human provenance and updates expected snapshots, retaining baseline, plan assurance, reports, findings and runs. It neither launches a specialist nor turns an unsuccessful process into success. Ordinary execution/recovery and unresolved-finding gates remain applicable.

Not hashing complete dependency trees is proportionate. These are human-provisioned resources, read-only to specialists, and large recursive hashes would add substantial repeated work without establishing dependency trust. **This is deliberately not automatic detection of every package edit.** A nested in-place update can leave bound root/marker identities unchanged. The Manager must save/refresh after every provisioning/update, rerun diagnostics and obtain a fresh invocation preview. Onboarding and Settings state this responsibility clearly. Approved package sources, install scripts and resource contents remain human responsibilities; grants must contain public/runtime material only.

## 4. OA-21 assessment

`workflow.py:653–701` centralises eligibility: only the current engineering implementation plan, awaiting plan review or implementation, before any implementation run/authorisation, and without pending recovery/Git/delivery restrictions. Historical documents, review findings, acceptance reports and execution evidence do not become editable. The UI and mutation route reuse this eligibility check (`web.py:672–680, 971–985`).

Edit/Preview/Save revision/Cancel reuse the existing editor. Preview does not persist; Cancel navigates away; Save requires the current content hash, bounded nonblank text and explicit confirmation of the displayed structured contract. It writes a new Manager-authored document with parent provenance. Earlier specialist reports and revisions remain retained. The effective amended artifact supplies subsequent `prior_reports` and changes approval bindings.

Saving clears current plan binding/disposition and archives validation assurance/selections, returns to plan review and adopts the current process baseline. Independent review remains available and recommended; explicit Manager plan acceptance remains a separate reasoned decision. Historical findings still require their existing resolution/disposition controls.

Markdown cannot alter structured scope, scope roots, adopted paths or validation commands. Consistency is established through the displayed contract, Manager attestation and subsequent review, not semantic parsing. Backend instructions explicitly subordinate prose to structured authority. Material contradictions require revision/replan. This is proportionate to a Manager-authored document facility; a natural-language enforcement framework is unwarranted. Editing, previewing, saving and cancelling require no specialist invocation.

## 5. Security and approval integrity

The native policy continues to disable command networking, keep Git metadata and installed environments read-only, deny sensitive project leaves and `/etc`, and isolate transient outputs in scratch. Authentication files are neither copied nor granted by the new workflow. Fixed resource variables cannot supply shell startup or loader flags. Path resolution and overlap checks prevent granting another checkout or private Factory roots through the new settings controls.

Environment saves require a current revision and Manager rationale/approval; invocation requests bind the effective environment/resources and retained diagnostic reference. Changes invalidate stale invocation previews. Native contract fingerprints invalidate old compatibility evidence; the operational global and project statuses currently both report `verification-required`. Project write compatibility remains layout-specific: creating an environment directory requires renewed acceptance. Environment diagnostics do not substitute for either compatibility gate.

Engineering scope remains an approval contract checked against snapshots, not per-file OS isolation inside the writable repository; the existing preview states this limitation. The changes do not weaken that model. Whole-tree resource identity limits and human attestation likewise must not be presented as stronger assurance than implemented.

## 6. Engineering proportionality

The change is bounded: no new dependency, specialist role, workflow framework, browser service or provisioning daemon. It reuses profiles, evidence files, approval digests/tickets, the document editor and existing review stages. The added tests address meaningful boundaries: stale configuration/approvals, forbidden resources, diagnostic freshness, provenance/assurance and partial implementation followed by human provisioning. The JavaScript wrapper fixes repeated lexical initialisation after document replacement; the associated regression has functional value. Updating the old HTML assertion to inspect rendered text is justified by baseline UI-02 markup.

No additional broad suite, coverage target, technology-specific package abstraction or general refactor is recommended. The environment JSON/path form is technical but workable for the intended Manager; the Python/Node procedures make the required installation sequence concrete.

## 7. Human-led verification assessment

Existing operation adequately accommodates human checks. `Harness.note` (`workflow.py:1916–1928`) records explicitly human-reported observations without changing the engineering stage or invoking a specialist. Record repository revision, commands, runtime/browser versions, outcomes, skips and observations there. Current command selection (`workflow.py:930–965`) can exclude human-only installation/browser commands with a rationale while preserving the reviewed plan. Clarification direction can explain those exclusions without replanning. Report actual specialist checks separately from supplied human results.

Manager review previews and final closure already support explicit human acceptance without another specialist run (`workflow.py:704–745, 2085–2130`). Outstanding findings retain their own gates. Use those controls where human verification completes acceptance; do not commission repeated engineering merely to run unavailable browser automation. Document feedback during planning/implementation can reset planning, so **Record observation** or clarification direction is the suitable mechanism for verification evidence that does not change scope.

Chrome's retained `shutdown: Operation not permitted` evidence demonstrates a restricted execution limitation. A passing Chrome version check does not resolve it. Human execution outside that boundary is valid under the Manager decision; visual design, interaction quality and final UI acceptance remain human responsibilities. Focused repeatable functional browser tests may run externally when useful. Neither additional browser infrastructure nor weaker security is required.

## 8. Findings and recommended corrections

**ENV-OA-IR-01 — Optional improvement: align browser handover guidance with the Manager decision.**

- Location: `docs/onboarding.md:414`; related implementation-report handover at `docs/reviews_and_reports/20261218/2026-12-18-env01-oa21-implementation-report.md:73`.
- Evidence: guidance keeps browser-dependent verification outstanding until a compatible browser/native-boundary combination exists, omitting the now-authorised human execution route. This is more restrictive than the current commission. The application itself has no mandatory Chrome-success gate.
- Impact: following that instruction literally could unnecessarily delay production work or prompt repeated specialist attempts. It is not a security or runtime blocker.
- Recommendation: update onboarding/current handover to distinguish unavailable restricted automation from human-executed checks and product acceptance. Preserve the historical failure evidence. Until then, apply the explicit Manager decision and this report's operational instructions; no code change is a prerequisite to resumption.

**ENV-OA-IR-02 — Non-blocking operational limitation: restricted Chrome launch unavailable.** Source/evidence: `compatibility.py:666–674` correctly limits diagnostic claims; retained `/tmp/env01-native-1k66pjsb/browser-boundary-evidence.json` records exit 134 and denied `shutdown`, with no screenshot. No application correction is required on that basis. Allocate browser checks to human operation and record their actual outcomes. This is distinct from any future observed application failure, which must be assessed on its own evidence.

No blocking defects or material regressions were demonstrated. The explicit refresh/attestation responsibilities described above are sufficiently disclosed design limits, not additional corrective work items.

## 9. Actual independent verification

Commands ran from the Factory checkout with disposable test data. No full 398-test rerun, inference, operational activity mutation, service restart, target source change, commit, push or deployment was performed. Only this report was added to the checkout; disposable probes/evidence were written under `/tmp`.

| Command/check | Outcome and limits |
| --- | --- |
| `git rev-parse HEAD`, `git status --short`, cumulative `git diff`, `git diff --check` | Baseline confirmed; all changed implementations inspected; whitespace check passed. |
| `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_oa15_26.py tests/test_execution.py::test_new_manifests_then_human_provisioning_preserve_completed_work tests/test_ui_refinement.py -k 'environment or provisioning or manager_plan or provider_selection' --tb=short` | 6 passed, 59 deselected. |
| `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_oa15_26.py tests/test_execution.py::test_new_manifests_then_human_provisioning_preserve_completed_work tests/test_engineering_validation.py --tb=short` | 54 passed; one JavaScript test could not start because inherited PATH selected `/snap/bin/node` and Snap confinement refused startup. |
| `env PATH=/home/mike/.local/node/node-v24.23.0-linux-x64/bin:/usr/bin:/bin .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_engineering_validation.py::test_shared_form_feedback_duplicate_guard_and_failure_recovery tests/test_ui_refinement.py -k 'provider or feedback' --tb=short` | Failed-start test and relevant UI behaviours passed: 8 passed, 19 deselected. No application/test modification. |
| Same explicit PATH, `python -m pytest` selecting `test_native_environment_and_dependency_preflight`, `test_native_boundary_changes_preserved`, `test_native_transport_failures_keep_partial_changes`, `test_native_documentation_and_context_only_authority` in `tests/test_execution.py` | 11 passed. Trusted fake native transport tests; not authenticated specialist evidence. |
| `.venv/bin/python /tmp/env01-independent-native-review.py` | Final run passed outside the development sandbox, using actual generated native read-only/scoped-write policies. Python 3.10.12, Node 24.23.0, npm/npx 11.21.3 startup; locally prepared fixture module reads; dependency/Git writes and `/etc` reads denied in both profiles; environment refresh made previous diagnostics historical. No model turn. Final evidence home: `/tmp/env01-independent-review-ypbljhe_/workspace`. |
| Read-only JSON/hash/process/snapshot inspection of existing Activity 01; `compatibility.status` | Established section 2's activity facts and section 5's current compatibility prerequisites without controller mutation. |

The initial nested diagnostic attempt could not construct its socket boundary. After authorised execution outside the development sandbox, version checks passed; a subsequent probe step correctly refused my overlapping scratch/resource layout. Correcting only the disposable probe layout produced the final passing result. These startup/probe failures are not application defects. The fresh native probe prepared fixture modules directly; it did **not** repeat npm/pip package installation or browser launch.

Separately inspected implementation-author evidence: the digest of the referenced retained diagnostic assessment matches its project reference; its Python/Node/npm/npx/Chrome version results are present. Read `/tmp/env01-lifecycle.py`, its lifecycle JSON/log, the network probe source/log with host listener positive control and restricted EPERM, browser failure JSON, UI driver/final log and `/tmp/env01-final-suite-verified.log` (398 passes). Inspected `/tmp/env01-ui-plan-preview.png`. These support the author's account but are **retained evidence inspection**, not independently repeated package installation, network probe, browser walkthrough or full regression execution. Screenshot inspection does not constitute final human UI acceptance.

## 10. Outstanding human decisions and operational prerequisites

1. Adopt the implementation and reload the existing Factory through its normal owner-controlled launch procedure; refresh the browser. Preserve the existing data home, project and activity.
2. Verify and explicitly accept current installed Codex compatibility and the actual project's write profile. Both are currently stale under this checkout's contract. Existing Git preparation is recorded for `factory/publication-platform-foundation`; inspect it rather than recreating the activity or branch unnecessarily.
3. Configure the specified persistent Node runtime: search directory `/home/mike/.local/node/node-v24.23.0-linux-x64/bin`, read grant for its narrow installation root, and `node`, `npm`, `npx` diagnostics. If required, approve a persistent public OpenSSL configuration resource and set `OPENSSL_CONF`. Use no temporary review paths. Save with rationale/approval and run restricted diagnostics.
4. Retain the current plan and successful independent review. Use existing validation selection to exclude `npm ci` and `npm run test:reader` from specialist execution, recording human installation/external browser allocation. Provide clarification direction that meaningful browser checks and all visual/product acceptance are human-led. Do not remove their acceptance obligations or represent them as specialist passes. Other unsupported checks, if encountered, require explicit recorded handling rather than inferred success.
5. Preview and approve the initial implementation to create scoped manifests/ignore rules and stop for missing dependencies. With the specialist stopped, inspect the manifest and perform human provisioning using the approved package source/install-script policy. Initial lockfile creation uses the documented installation procedure; do not demand `npm ci` against a nonexistent lockfile.
6. Configure `package-lock.json` as an exact human provisioning file; add any other actual generated maintained file only if already in reviewed scope. Refresh environment resources after installation, run diagnostics, inspect/approve provisioning continuation, and renew write-profile acceptance when the environment-directory layout changes. Approve the next invocation separately. Unexpected drift, unsuccessful execution or protected owner changes retain their separate recovery/revision controls.
7. Perform meaningful external browser checks and manual visual/usability verification against the implemented revision. Record actual human results and any unavailable checks through observations/direction and explicit acceptance; retain real defects as findings/corrections. No new specialist invocation is required merely to record these observations or make a Manager acceptance decision.

Package trust/install-script approval and final product acceptance remain human decisions. No additional decision about weakening execution security or making restricted Chrome mandatory is needed.

## 11. Recommendation on resuming Beyond the Interface

**Resume Activity 01 under the existing independently reviewed plan once the pre-execution configuration, compatibility acceptance and verification allocation above are recorded.** Provision dependencies after scoped manifests exist, then use controlled same-stage continuation. No replacement activity, automatic replan, new browser infrastructure or repeat plan review is justified by the evidence inspected. A substantive plan amendment would, correctly, require renewed assurance for that revision. Final delivery remains conditional on actual engineering results and explicit human product acceptance.
