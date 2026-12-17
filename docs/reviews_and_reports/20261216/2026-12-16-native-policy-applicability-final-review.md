# C-FINAL-001 — Final acceptance review

16 December 2026 · Focused independent verification · Real execution disabled

## Decision

**C-FINAL-001: resolved. Recommend acceptance of the correction.** The actual invocation now receives a fail-closed effective-policy check, redacted policy evidence is included in its existing approval, and a fresh pre-transport check rejects changed applicability before supervision.

No demonstrated defect found in this focused review materially prevents the first read-only planning stage of `factory-test / engineering / native-validation`. Proceed through the existing current compatibility verification/owner acceptance and separate activation/invocation authorisation. No additional general development, complete native investigation or demonstration agent is warranted by these results.

This recommendation does not enable execution or accept compatibility for the owner. Real execution remains disabled.

## Review basis

Reviewed the original C-FINAL-001 finding in `2026-12-16-native-integration-final-review.md`, the focused correction report, corrected compatibility/backend/controller source, fixed native role configuration, relevant maintained tests and retained native diagnostic evidence. The review was confined to policy applicability, approval integrity, authority preservation and proportionality. Accepted architecture and repository-directory authority decisions were not reopened.

The implementation report's 152-test result and native timings are implementation-stage evidence. The independently executed results below are separate. No native Codex process, account diagnostic or authenticated model turn was launched during this review; native investigations were not repeated. Local compatibility status inspection reads identity/evidence only.

## Findings against the acceptance scope

| Requirement | Independent assessment |
| --- | --- |
| Actual invocation context | `CodexBackend.prepare()` constructs configuration for the registered request and native authentication home. `invocation_policy()` rebuilds the fixed role configuration, uses the actual cwd/provider environment and explicit model/reasoning, and checks effective policy plus account/workspace continuity. The context digest covers repo, cwd, stage, role, authority, selected configuration and model/reasoning. |
| Unsafe or unknown capabilities | The existing effective-policy checker remains authoritative for the required profile, networking, environment and capability disables. The loader relationship check rejects unmasked inherited authority, unknown layers/features/discovery routes, hooks, and enabled or unknown MCP entries, including entries in disabled project layers. Unknown account identity or managed-requirements response also blocks. |
| Exec-applicable loading | The correction explicitly accounts for exec's user-config/rule exclusion. The normal RPC result is admitted only within the checked shared-loader relationship: inherited authority fields must be covered by explicit invocation settings, while simple trust/presentation settings cannot introduce an unmasked route. Retained native loader source and focused native positive/negative evidence support this bounded relationship. It does not claim identical complete configurations or implement another TOML merger. |
| Existing approval binding | `request.execution.policy` is included before the controller computes its existing request digest. Timings/timestamps do not enter this evidence. The independent controller check confirms that changing policy evidence changes the approved digest. |
| Policy changes after approval | `_transport()` obtains fresh evidence and requires exact equality before transport-file creation or supervision. Account/workspace, layer/version, requirements, context and configuration changes are covered. Compatibility/current executable identity is checked again after the diagnostic interval. An independent controller-level requirements change after approval was rejected before supervision. |
| Specialist authority and repository protection | The fixed read-only, scoped-write and context-only mappings remain. Git/environment read-only grants, sensitive-path denials, scratch-only tool HOME, command networking restrictions, dependency checks, canonical fixture restriction and repository-baseline checks remain in the reviewed paths. Maintained authority, drift and approval regressions pass; no authority widening was found. |
| Unchanged valid policy | The immediate approval input reread reuses only the just-approved evidence after checking its rebuilt context. Transport still performs fresh validation. The independent successful controller check used exactly one owner approval and two policy diagnostic sessions. |
| Infrastructure and compatibility separation | The change reuses existing modules, native configuration, RPC, checker and approval records. There is no new service, isolation layer, background monitor, configuration subsystem or routine owner decision. Production preparation/transport call `invocation_policy()`; the 37-check `run_checks()` remains in explicit compatibility assessment, not each invocation. |

The original defect was reliance on generic package evidence and separate historical project/account observations at launch. Those observations are no longer the invocation's authority: fresh actual-context evidence is now required at preparation and checked again at the transport boundary.

## Actual independent verification

From `engineering-harness`, using the existing prepared environment:

```bash
env NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -B -m pytest -q \
  tests/test_compatibility.py tests/test_execution.py tests/test_approvals.py \
  -k 'not offline_boundary_probe' -p no:cacheprovider \
  --basetemp=/tmp/n3-policy-acceptance-independent --tb=short
```

**102 passed, 1 deliberately deselected in 48.58 seconds; no skips.** This independently exercises the maintained policy, compatibility, fake transport, role/repository protection and approval regressions. It is not a rerun or relabelling of the implementation-stage 152-test selection or native 37-check assessment.

Two additional independent checks were retained in `/tmp/test_n3_policy_acceptance_workflow.py`, using the maintained disposable repository/fake executable fixtures and synthetic metadata RPCs:

```bash
env PYTHONPATH=src:tests NODE_BINARY=/snap/node/current/bin/node \
  .venv/bin/python -B -m pytest -q /tmp/test_n3_policy_acceptance_workflow.py \
  -p no:cacheprovider --basetemp=/tmp/n3-policy-acceptance-workflow --tb=short
```

**2 passed in 1.09 seconds; no skips.** Both traverse the controller's actual `next()`/approval/reread/transport path:

- Unchanged policy: one approval, two diagnostic sessions, successful trusted fake planning result.
- Requirements changed by the approval callback: one approval, two diagnostic sessions, rejection before supervision, `process_started=false` and unchanged disposable source.

Both also verify the request digest binds the policy evidence. They add no maintained infrastructure and invoke no native agent. Any compatibility acceptance in these fixtures is disposable synthetic test data, not acceptance of installed Codex or a real operational record.

### Retained native evidence and currentness

Independently compared the three source hashes in `/tmp/n3-policy-applicability-native.json` against current `compatibility.py`, `backends.py` and `workflow.py`: **all match**. Inspected its reproduction driver and method trace. The trace contains only configuration/account/requirements diagnostic methods; retained results show identical valid evidence, admission of safely masked project settings, rejection of inherited enabled MCP and unchanged synthetic source.

These are independently checked retained implementation results, not newly executed native results. The evidence/status inspection is recorded in `/tmp/n3-policy-acceptance-evidence-check.json`. No successful native investigation needed repetition for this review.

Read-only operational status remains **verification-required**, with **no current assessment** and **no last owner acceptance**. The preserved contract fingerprint is `cab2a8e58896b94c1a27c660ff744ac5a0469d12bcec77c3d06d254b26270e21`. Historical package evidence was not automatically promoted across the source update. No compatibility record was written during this review.

## Overhead and limitations

The retained final-source measurements are **1.180 seconds for preparation policy validation** and **1.417 seconds for pre-transport policy validation**, totalling **2.597 seconds**. The separate **0.423-second** local compatibility-status measurement represents the main component of the additional post-policy freshness check; it was measured with a stale record, not a successful owner-accepted live transport. These timings were inspected here, not independently remeasured.

This overhead is proportionate to two bounded native metadata sessions per engineering invocation, preserves the existing single approval, and avoids both a third diagnostic on the immediate input reread and per-invocation execution of the 37-check assessment. It adds seconds of validation, not another owner workflow. No performance correction is justified by the retained measurements or independent call-count verification. Complete live invocation latency remains unmeasured.

The relationship checker intentionally rejects unsupported inherited configuration rather than assuming it harmless. Validation remains a pre-transport observation across separate native processes, not an atomic freeze of externally changing account policy. That disclosed limit does not establish a new defect or justify another isolation service in the accepted local single-owner architecture.

Actual inference entitlement, ephemeral execution, structured results, terminal events and usage remain for the genuine planning stage. The known target-specific write limitations remain separately gated and do not prevent this read-only objective. No new claim of authenticated model-facing execution acceptance is made here.

Complete HTTP/middleware and relevant owner browser acceptance remain outstanding. This review did not run `tests/test_ui.py`, browser checks or the deliberately deselected offline boundary probe. Existing UI-driven real-execution acceptance conditions remain; direct route tests and historical browser evidence do not replace them. The corrected activity action bar was not changed by this correction or review.

## Recommendation for the existing activity

Accept C-FINAL-001 as resolved. Obtain a current compatibility result through the existing routine procedure and the owner's explicit compatibility acceptance; the source-update freshness gate must pass normally. Then separately authorise activation for only the existing `factory-test / engineering / native-validation` planning stage and approve its exact inputs through the existing mechanism.

The real preview must validate its own actual registered context; disposable diagnostic evidence cannot substitute for that gate. Preserve the existing baseline and handle drift through the accepted explicit mechanisms. Stop after the planning result and terminal source/Git verification for owner review. Later stages remain separately gated.

**No remaining demonstrated correction defect blocks that progression. Current compatibility acceptance and explicit execution authority remain required operational prerequisites.**

Work stops with this report. Application source, registered repositories and existing activities were not modified. No real compatibility acceptance, authenticated agent/model turn, dependency installation, commit, push, merge or deployment occurred. Real execution remains disabled.
