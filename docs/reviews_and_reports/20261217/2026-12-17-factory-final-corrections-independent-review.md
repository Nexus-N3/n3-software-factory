# Final independent correction review — N3 Software Factory

17 December 2026

## Executive assessment

**IR-01, IR-02 and IR-03 are resolved at implementation level. Proceed to the maintained regression suite and separately authorised genuine operational acceptance.** No remaining material implementation defect or regression was established. Further corrective development is not justified by this review's evidence.

The corrections extend the existing admission and lifecycle mechanisms proportionately. They introduce no new workflow, specialist, provider subsystem, dependency or architectural abstraction. Source inspection and trusted fake-provider checks support the implementation conclusions below; they do not establish authenticated native isolation, account/model operation or specialist competence. IR-04 remains an operational acceptance obligation.

## Baseline and preservation

The repository is `engineering-harness/` within the supplied workspace. The workspace parent is not itself a Git repository; initial parent-directory status/log attempts returned exit 128. Inside the repository, `git status --short` was empty and `git diff --exit-code HEAD` returned zero. `git log --oneline --all` contains the single baseline commit `a6509c10301b30ae440a8cc421cae30d92a29195`, “Establish N3 Software Factory baseline following US12 and hygiene corrections”, dated 17 December 2026, 13:42:52 +0200.

The committed tree includes source, maintained tests, governance, examples and documentation. Current reviewed contents match that baseline. This commit follows correction implementation and cannot prove the earlier implementation or attribute correction changes. Git state was not modified.

I independently compared current file SHA-256 values with `/tmp/factory-corrections-baseline.json`. All **34 historical reports** in that manifest remain identical, including the original independent review. Twelve existing files differ: the eleven source/test/policy/current-documentation paths listed in the corrections report plus `tests/test_cli.py`. The additional test-file difference is a preservation-accounting limitation, not evidence of a defect: the manifest stores hashes rather than recoverable earlier contents, so its earlier change cannot be reconstructed or attributed here. The corrections report's claim of only eleven changed existing files is not an exhaustive description of the current snapshot relative to that manifest. No historical-report loss or current production problem follows from this discrepancy.

## Finding dispositions and source evidence

### IR-01 — Resolved in source and focused fake-provider verification

`src/engineering_harness/process.py:7` defines the unchanged fixed contracts and three workflows. Documentation draft, independent review and revision retain read-only authority; operational guide, assistance and guide review retain context-only authority.

`workflow.py:31–89` now admits stages from the selected fixed workflow, with engineering-only clarification. It validates identifiers, stored project/activity identity, current stage (except the deliberate clarification exception), purpose, role, authority, repository identity, working directory and absence of operational dependency reads. Restricted execution rereads the correct activity group and requires running state, the active run, a recorded matching request approval, a valid whole-request digest and matching transport run identity. Scoped writes still require current target-write acceptance. Merely broadening the admitted workflow kinds does not bypass these controls.

`workflow.py:438` constructs requests through the existing process/context/approval machinery. Operational requests use no repository, no dependency reads, empty observed repository evidence and `/` as working directory. Documentation continues to use the registered repository. `provider_readiness` uses the same admission mechanism. `load_backend` still selects the shared restricted adapter, and CLI and UI invoke the shared service rather than introducing alternative execution routes.

`tests/test_activation.py:328` exercises documentation draft, selected revision, independent resolution and closure, and repository-free operational guide/assistance/review. The interface cases at line 376 exercise CLI creation/preview/interactive approval and UI endpoint/ticket/worker execution, including replay denial. Invalid stage/role/authority/activity/directory combinations, resource-grant attempts and invalid source changes are rejected. Direct endpoint tests establish no HTTP middleware result.

Recovery is coherent without a repository. `workflow.py:918` (`_observe_native`) records empty evidence only after cleanup is established; unknown cleanup returns unknown evidence. Failure handling around line 881 retains reconciliation when termination is unknown. `state`, `_reconciliation_execution`, `confirm_processes_stopped`, `reconciliation_preview` and `reconcile` preserve the existing explicit process-stop and digest-bound adoption sequence. Operational reconciliation avoids source snapshots and can replan after recording empty repository evidence. The failed operational structured-response test verifies the known-cleanup retry path. Unknown-cleanup recovery was inspected for repository-free handling; the existing executed unknown-cleanup test uses an engineering fixture, so this is not a claimed end-to-end operational recovery execution.

Engineering, hygiene and clarification retain their existing contracts, write-profile requirements, scope checks, review/acceptance gates and reconciliation controls. Focused existing tests passed as recorded below.

### IR-02 — Resolved; minor evidence-accounting qualification above

`docs/architecture.md` now describes restricted production dispatch, actual native configuration and supervision, current fingerprint-based compatibility rather than a version allowlist, registered repositories, separate Git approvals and production PDF isolation. Its current native-workflow section correctly separates read-only documentation from context-only operations and explicitly leaves genuine acceptance outstanding.

`docs/onboarding.md` distinguishes the historical B2 stage from the current restricted native workflow and explains documentation/guidance entry points and acceptance prerequisites. `docs/ui-onboarding.md` describes the shared readiness/approval/recovery paths and acknowledges outstanding HTTP/browser verification. These descriptions agree with the inspected implementation. No material operating contradiction was found in the corrected current guidance.

`policies/security.md` broadens authorised admission to the three fixed workflow kinds while retaining exact invocation approval, compatibility, effective authority validation, scoped-write verification and separate external-operation authority. This amendment does not confer operational command execution on guidance specialists. Historical reports remain historical evidence, not current guarantees. The hash-manifest discrepancy noted above qualifies the corrections report's preservation accounting only.

### IR-03 — Removal justified

Searches of maintained source/tests and current entry documentation found no `candidate_argv` or `decode_candidate` references. Historical reports preserve their earlier existence and prototype-only callers. No documented public consumer contract or configuration dispatch to these methods was found. The post-correction initial Git commit cannot supply earlier caller history; undocumented external consumers cannot be exhaustively excluded.

`backends.py:83` retains native preparation; `_transport` uses `configuration.argv`, executable/acceptance/policy revalidation, supervised execution metadata, bounded strict JSON/schema handling and shared semantic result validation. `candidate_schema`, backend classes, validation, supervision and native integration tests remain. `tests/test_execution.py` still covers actual argv/configuration, cumulative/source boundaries, failed responses, cancellation, detached children, parent death, recovery and policy drift. Current authority integration checks passed. There is no evidence-based reason to restore obsolete helpers or introduce a deprecation subsystem. Persisted activities do not depend on these Python method names.

## Execution authority and security

The isolation conclusion rests on configuration and validation, not on `/` or omission of a repository field alone.

`configuration.py:133` builds a restricted named filesystem profile with `:minimal` runtime reads, narrow executable and authentication-helper reads, explicit denials for `/etc`, `/nix/store` and `/run/current-system/sw`, and one writable transport scratch area. Context-only configuration rejects both repository and dependency grants. It has no root read/write grant. `/` is a discovery/launch location, not an authority grant. Runtime reads and scratch access remain, so “context-only” does not mean literally no filesystem capability.

Documentation receives a repository read grant, read-only Git/environments and protected-leaf denials. Scoped engineering writes remain repository-directory authority with subsequent approved-scope observation; they are not falsely represented as kernel-enforced individual-file scope.

Configuration disables command networking, web search, shell tools for context-only roles, agent delegation, apps, plugins, hooks, images and shell snapshots. Provider and tool environments are separately allowlisted; tool HOME/TMPDIR point to scratch, while provider HOME/CODEX_HOME support native authentication. Therefore the provider process still has authentication/configuration access: intended tool restrictions must be enforced by native execution, not assumed from the parent process environment.

`configuration.argv` uses ignore-user-config/rules, strict parsing, ephemeral execution, explicit overrides and no interactive escalation. `compatibility.py:223–355` checks exact effective filesystem/network/profile restrictions, rejects profile inheritance and unknown/unmasked layer authority, rejects inherited enabled MCP/hooks and custom routing, validates account binding, and rebuilds configuration for the actual working directory. Root-level/system/managed configuration discovery is consequently still relevant when cwd is `/`; the implementation inspects discovered layers rather than assuming discovery disappears. `_transport` repeats policy checks before supervision and compares them with the approved evidence.

Compatibility checks also examine projected tool inventory and native permission profiles. None of those mechanisms was run against a genuine provider in this review. Their fake responses test validation logic, not the native loader's honesty or kernel/tool enforcement. The historical B1 evidence describes runtime expansion and offline command probes, with explicit limitations. It does not become fresh authenticated acceptance by inheritance. In particular, genuine context-only execution must establish unavailable shell/delegation/external tools, denied unrelated reads/writes, scratch-only writes and restricted networking across actual tool routes. No new weakening of execution security was established in the admission extension; actual enforcement remains IR-04 evidence to obtain.

## Verification performed

Commands ran from `engineering-harness/` unless stated otherwise. No full regression suite was run.

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider --basetemp=/tmp/factory-final-review-tests tests/test_activation.py -k 'not http' tests/test_execution.py::test_native_documentation_and_context_only_authority tests/test_compatibility.py
```

**107 passed, 1 deselected in 32.45s.** The deselected case is the maintained HTTP TestClient activation case. Compatibility evidence is synthetic; no genuine specialist was launched.

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider --basetemp=/tmp/factory-final-review-recovery tests/test_approvals.py tests/test_workflow.py tests/test_hygiene.py::test_general_hygiene_clean_result_and_read_only_guard tests/test_execution.py::test_native_unknown_cleanup_requires_owner_confirmation tests/test_execution.py::test_native_initial_failure_baseline_and_owner_input_provenance
```

**17 passed in 19.20s**, with one existing Starlette/httpx deprecation warning. These provide focused approval, workflow, hygiene and recovery assurance.

The preserved `/tmp/factory-minimal-testclient.log` shows startup stalling before Factory requests. I independently repeated the no-Factory-import reproduction:

```bash
PYTHONDONTWRITEBYTECODE=1 timeout -s KILL 8 .venv/bin/python -u -c 'import faulthandler; faulthandler.dump_traceback_later(3); from fastapi import FastAPI; from fastapi.testclient import TestClient; print("enter minimal TestClient", flush=True); c=TestClient(FastAPI()); c.__enter__(); print("entered", flush=True); c.__exit__(None,None,None)'
```

It printed the entry marker, stalled, emitted the three-second traceback in `anyio.from_thread` / `starlette.testclient.__enter__`, and was killed by the eight-second bound (exit 137). It never printed `entered`. This independently supports a host/dependency startup limitation without explaining its precise cause. It does not establish a Factory defect. The maintained HTTP hygiene/delivery scenario remains unverified here and must pass in the normal environment. No tests were weakened and no alternative testing infrastructure was introduced.

Read-only inspection also used `git status --short`, `git log -1 --format=fuller`, `git log --oneline --all`, `git ls-tree --name-only HEAD`, `git diff --exit-code HEAD`, `rg --files`, targeted `rg -n` searches, `cat`/`sed` source reads and a standard-library SHA-256 comparison of the preserved manifest. An exploratory search for a separate `native_policy.py` found no such module; the actual policy implementation was inspected in `compatibility.py`.

All tests used disposable scratch fixtures. Source, maintained tests, governance, historical activities and runtime workspace data were not edited. No dependencies were installed; no authenticated invocation, service restart, Git mutation or external operation was performed. This report is outside the repository.

## Remaining prerequisites and recommendation

No unresolved material implementation defect was demonstrated. The accounting qualification and unverified external helper consumers do not justify corrective development.

The Manager should run the complete maintained regression suite in the normal development environment, including unchanged HTTP startup, hygiene/delivery and applicable boundary checks. Load the reviewed application code under Manager control; this review leaves the running application untouched.

Configuration/backend/assessor fingerprints changed, so older installed-contract acceptance cannot be presumed current. Reassess and explicitly accept the installed contract and applicable engineering target-write layout through existing procedures. The security policy change also changes process digests: retain historical evidence and use explicit replan/new process baselines where the current process gate requires them.

Then complete separately authorised IR-04 acceptance through normal application entry points: real account/model execution, authenticated tool isolation (including context-only `/` execution), documentation review/revision, human-executed operational guidance, engineering delivery reproduction and specialist/hygiene judgement. Distinguish those outcomes from trusted scripted results.

**Recommendation: conclude corrective development for IR-01–03 and proceed to final regression and genuine operational acceptance. Full operational readiness is not yet established by this review.**
