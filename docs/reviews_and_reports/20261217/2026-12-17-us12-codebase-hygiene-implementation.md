# US12 implementation report — Codebase hygiene

**17 December 2026**

## Implementation

Codebase hygiene is a purpose within the existing engineering activity. The project’s commissioning form accepts a general review, optional scope or component focus, and supporting documents. Commissioning creates an activity with a sealed brief. Its first proposed invocation is the existing independent reviewer with read-only project authority.

The reviewer inspects the actual project and records evidence under the existing findings contract. Hygiene assessments distinguish verified issues, suspected issues, architectural recommendations and unrelated observations. Each finding also records the implications of correction. The assessment instructions cover usage beyond simple reference searches, including dynamic loading, plugins, external consumers and compatibility. A justified clean assessment can proceed to acceptance.

The controller derives potential correction paths from verified findings. The Manager selects findings, may add direction linked to the selection, and reviews the exact paths before approving the corrector. Findings with speculative evidence, protected work or paths outside the reviewed boundary cannot grant correction authority. A scope expansion can be commissioned through a fresh read-only assessment. No specialist invocation launches automatically.

The existing acceptance reviewer independently verifies selected resolutions and the proposed delivery contents. A selected hygiene correction must be accounted for before a readiness recommendation. Manager acceptance and local commit approval remain separate. The existing Git preparation, repository evidence and write-profile checks apply.

### Existing components extended

- The shared workflow controller records the hygiene purpose, chooses the initial review stage and binds correction authority to the selected findings and repository state. Existing records default to their original engineering, documentation or operational behaviour.
- The provider adapter supplies hygiene instructions to the existing reviewer, corrector and acceptance reviewer. The assessment response adds correction implications to the existing finding fields. Regular activity schemas are unchanged.
- The project form, activity and approval screens, finding decisions, reports and CLI expose the hygiene purpose and next action. No workflow definition, specialist, dependency or execution subsystem was added.

## Acceptance and evidence

| Criterion | Verification |
| --- | --- |
| 1–2. Commission with optional focus and context | The HTTP fixture used the existing project form and submitted a focus and a Markdown document. The trusted fake received both. The simulated general review began with a generated brief and no focus or attachments. |
| 3. Read-only initial invocation | The approved request and native permission projection used read-only access. Entry and exit snapshots matched. A simulated result proposing a write during the assessment was rejected. |
| 4–5. Evidence and Manager decisions | The fixture presented stable findings, source evidence and correction implications. It supported approval, rejection and deferral. It rejected correction approval for a dynamically loaded adapter and an unrelated owner file. The clean-result test reached acceptance without corrections. |
| 6–7. Correction and independent verification | The selected path alone was granted to the corrector. Additional Manager direction stayed attached to the selection. The fixture removed the retired formatter and kept the deferred legacy mapping. The application still printed its expected output, including when independently run from the proposed delivery tree without unrelated owner files. Approval replay was rejected at each invocation. |
| 8. Acceptance and delivery | After the independent review resolved the selected finding, the Manager accepted the fixture outcome and previewed a commit containing only the selected deletion. The test stopped at the preview and verified that the repository’s HEAD and unrelated staging were preserved. |
| 9–10. Existing use and reuse | The focused fixture compared a pre-existing activity record before and after the scenario. The maintained suite exercises existing engineering, documentation and operational activities. Hygiene uses their shared controller, approvals, findings and existing engineering stages. |

The tests use a marked disposable Git fixture, scripted simulated results and a trusted fake Codex executable. The fixture changes and application launch were real local operations on disposable data. They establish the approval, scope, verification and delivery mechanics. The quality of genuine hygiene discovery, assessment of external consumers and judgement about compatibility remains to be verified with a Manager-authorised activity.

## Validation

The final maintained regression run used the existing development environment.

```bash
NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q
```

**Result** 274 passed in 197.30 seconds, with one existing Starlette TestClient deprecation warning. The approved local run included the HTTP and isolation checks.

A focused run of `NODE_BINARY=/snap/node/current/bin/node PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider --tb=short tests/test_hygiene.py` passed both fixture scenarios. Compilation with `python3 -m compileall -q src tests` also passed. The first full run exposed a new Jinja filter dependency in the standalone lifecycle views. After removing that dependency, `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_ui_documents.py` passed all 11 tests.

A separate CLI smoke check ran `harness activity create PROJECT ACTIVITY --hygiene` and `harness activity next PROJECT ACTIVITY --preview` in a temporary workspace. The preview gave the independent reviewer read-only access. The source directory and invocation history stayed empty.

The owner’s running application was left in place. No genuine specialist invocation was started against an owner project. Historical activities, including Factory Test, were left untouched. The Factory’s own codebase-wide hygiene review was outside this implementation. No product or owner-project changes were committed, pushed, merged or deployed.

## Practical walkthrough

1. After choosing to load the updated application, open a registered project and select **Commission work**, then **Codebase hygiene review**. Name the activity. Leave the focus blank for a general review, or describe the relevant component or directory. Attach any architectural notes, compatibility requirements or examples using the existing document picker.
2. Select **Preview next action**. Check the focus and read-only repository authority. For genuine use, confirm the applicable Codex compatibility assessment and explicitly approve the reviewer. To exercise the mechanism offline, run `NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q tests/test_hygiene.py` from the Engineering Harness checkout. It exercises both the fixture with findings and a clean simulated outcome.
3. Review the assessment and its findings. Use **Ask the Factory** for evidence or compatibility questions. Select verified findings for correction or record deferral or rejection. Use **Direct selected corrections** for refinements that stay within the selected scope. If changes need additional paths, request reassessment.
4. For selected native corrections, approve local Git preparation and verify the project write profile where required. Preview the correction and check the exact files before approval. After correction, approve independent acceptance review. With a clean assessment or after declining the selectable work, proceed to acceptance without a correction invocation.
5. Review the practical verification, unresolved limitations and proposed delivery. Accept and close when satisfied. If accepted changes exist, preview and separately authorise a local commit. A review with no delivery changes has no commit to authorise.

The provider contract fingerprint changes with the updated adapter. Reverify and accept the installed Codex contract and applicable project write profiles before genuine use. Existing activity records require no data migration. Existing supported repository layouts, protected work and role permissions continue to govern what can be assessed or changed.
