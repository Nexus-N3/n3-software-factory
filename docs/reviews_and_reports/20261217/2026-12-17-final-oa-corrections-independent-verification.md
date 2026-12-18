# Final independent verification — N3 Software Factory

17 December 2026 · cumulative working tree against `a6509c10301b30ae440a8cc421cae30d92a29195`

**Recommendation: accept IR-OA-001–004 and resume Manager-led operational acceptance.** No remaining material defect or demonstrated material regression was established. This accepts the commissioned corrections; it does not establish genuine operational acceptance.

The three commissioned reference reports, actual cumulative source/policy/UI/test changes and new implementation files were inspected. The Manager's latest approved manual status-check requirements govern over the earlier review's superseded expiry/session recommendations.

## Verification results

| Correction | Result and evidence |
| --- | --- |
| IR-OA-001 — manual status check | **Verified.** `capacity.py` projects provider percentages and reset times. Settings presents supplied five-hour/weekly/other windows, restrictions and the last successful check timestamp; the global summary explicitly labels the last successful check. Failed checks clear percentages, report the unsuccessful attempt and retain the historical success time. Ordinary rendering reads the saved projection without provider RPC. Automatic refresh, expiry, persistent account association, session monitoring and automatic invalidation are excluded requirements. |
| IR-OA-002 — Manager disposition | **Verified.** `workflow.py` uses one shared disposition predicate for material-finding eligibility. Explicit rejection/deferral addressing blocking consequences and risk acceptance require rationale and can permit progression. Generic deferral/rejection and approved unresolved corrections still block. Findings retain open status, evidence, recommendations and decision history; labels distinguish Manager disposition from independent resolution. Same-plan return avoids unnecessary replanning, while material revision/replacing work prevents resurrection. Reversing a disposition invalidates plan acceptance. Bound plan acceptance, Git preparation and invocation remain separate approvals. |
| IR-OA-003 — command output | **Verified.** Matching server/poll event identities allow `factory.js` to reuse nodes and retain open/closed output while adding chronological events. Duplicate identities consume distinct retained nodes. The 40-event display bound, 200-event projection bound, command/output limits, redaction, template escaping and DOM `textContent` remain. Focused checks cover polling failures, terminal transitions and native execution/history through fake providers. |
| IR-OA-004 — capacity cache | **Verified.** Saved projection validation and advisory read-error handling keep malformed/unreadable caches from breaking ordinary pages. An explicit successful check replaces invalid saved data. Native diagnostic-only RPC and within-check account-consistency protections remain effective. |

`AGENTS.md` clearly separates repository development instructions from internal specialist policies, prompts and stored application evidence. Its clarification is proportionate, preserves operational restrictions and introduces no contradictory instruction layer. Updated shared review/approval policies agree with controller disposition semantics. Existing execution security, repository integrity, compatibility, scope, protected-path, Git and invocation approval checks remain independent of finding eligibility.

## Independent checks

All execution tests used disposable targets and scripted/trusted fake providers.

```bash
NODE_BINARY=/snap/node/current/bin/node PYTHONDONTWRITEBYTECODE=1 \
  .venv/bin/python -m pytest -q -p no:cacheprovider \
  --basetemp=/tmp/oa-final-independent-focused \
  tests/test_operational_acceptance.py \
  tests/test_ui_refinement.py::test_b3_javascript_polling_metadata_and_lifecycle \
  tests/test_approvals.py tests/test_workflow.py
```

**56 passed in 49.99s.** Coverage includes meaningful dispositions and retained history, approved/generic blockers, material-revision boundaries, stale approvals, repository/reconciliation/pending-Git restrictions, native Git/write compatibility, cache replacement, provider-free rendering, output expansion and execution lifecycle.

Six selected existing independent probes from `/tmp/oa_independent_probes.py` also passed (**6 passed, 5 deselected in 3.35s**): prohibited RPCs rejected before launch; account changes/mismatched usage rejected; recovery rejects altered plan/request evidence; rejected responses remain outside specialist input after disposable recovery. Superseded defect-confirmation probes were excluded. No test framework was added.

Reviewed the reported complete result: **320 passed, one existing Starlette/httpx deprecation warning, no skips, exit 0**. Independent collection confirmed **320 tests**. The complete suite was not rerun; its reported pass result is distinguished from the focused results independently reproduced here. `git diff --check` passed.

## Recovery and operational handover

**The established csv-inspector same-stage recovery remains appropriate.** Independent read-only checks confirmed pending-15 request digest/approval, cleanup, stopped supervisor, unchanged current source/Git, accepted report hashes and response-fixture identity. The response remains 5,963 bytes, SHA-256 `3e3292a1e765d313ddb33763399a46418374359c4dc6bb0b5292bb1d4fd9f219`. State remains blocked at plan review; the pending-13 plan is retained, PR-001 remains resolved by pending-10, and PR-002 remains open with approved correction.

Remaining Manager-led obligations are:

1. Load the corrected application under Manager control and reassess/accept applicable native compatibility and target write compatibility.
2. Walk the live browser lifecycle, polling/output readability, cancellation/cleanup, history and rejected-response inspection; perform a current authenticated manual account check.
3. Obtain a fresh recovery preview and explicit approval, rechecking termination and unchanged evidence at decision time; then separately commission plan review to verify PR-002 while retaining PR-001 history. Git preparation and implementation require their own approvals.
4. Complete genuine specialist engineering, isolation, portable validation, independent review and delivery acceptance across the applicable workflows. Fixture results do not establish specialist competence or delivered software correctness.

No additional corrective development is recommended. Only this verification report was added: existing repository files were checked against pre-verification hashes. No live recovery, genuine specialist invocation, target change, Factory stop/restart, staging, commit, push, merge, publication or deployment was performed.
