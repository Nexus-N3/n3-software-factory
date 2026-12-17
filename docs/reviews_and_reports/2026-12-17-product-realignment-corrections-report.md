# N3 Software Factory product realignment corrections

**17 December 2026**

## Corrections and evidence

| Deficiency | Cause and correction | Evidence |
| --- | --- | --- |
| F01 Essential documents | The requirements editor previously accepted pasted text or loaded Markdown into that editor. Direction stored only ad hoc text and screenshot payloads. Registration, commissioning, requirements revisions and direction now accept Word, PDF, Markdown, UTF-8 text, PNG and JPEG. The Factory retains byte-identical originals with project, activity, revision or direction references. Word extraction preserves headings, lists, table rows and supported embedded images. PDF import combines page-labelled layout text with page images for scans and graphics. | Local HTTP fixtures supplied equivalent Word, PDF and Markdown requirements. The approved planning records and native-adapter prompt contained the requirement. The fixtures downloaded the retained originals and verified a Word heading and table, a PDF text page, a graphical PDF without extractable text and a PNG provided during direction. The trusted fake received rendered and uploaded images through the invocation attachment path. |
| F02 Ordinary correction | Direction previously invalidated the reviewed plan for every current-work input. Pathless Manager findings also forced planning. **Request a correction** now records what the Manager observed, uses the existing finding and correction flow and lets the corrector locate the affected code inside the reviewed scope. The Manager still explicitly approves the invocation and independent verification. Material requests can go to separate commissioning or explicit reassessment. | The trusted fake changed the fixture function’s return value from 42 to 43 through a pathless request. Its run history shows implementation, correction, independent implementation review and acceptance, with no second planning or plan-review run. It recorded independent resolution of the Manager finding and preserved the original branch, unrelated owner file, original reports, decisions and invocation evidence. |
| F03 New work in an existing project | New work previously required returning to the project form and supplying a technical identifier. **Commission a new activity** is available from the project and from related work. The Manager can supply the outcome and documents while the application proposes an activity identifier. If an earlier activity is linked, its identifier and an available report excerpt are preserved as context. | The fixture commissioned a distinct export feature and verified that it began at planning in the same project with a link to the earlier activity. The earlier activity state stayed identical. |
| F04 Clarification | The explanation preview reused the detailed engineering approval screen and required typing an approval statement. The question preview now focuses on the question and reference, with a single explicit **Approve one explanation** confirmation and expandable evidence. The latest answer and follow-up are available in the activity. | The HTTP fixture referenced an exact plan revision, received an answer and asked a follow-up that carried the retained exchange. Stage, status, plan binding, requirements, findings and repository snapshot stayed unchanged. Missing approval and replayed tickets were rejected for every tested specialist invocation. |
| F05 Manager experience | Compatibility details and technical provenance competed with the next decision. The activity exposes practical verification, source inspection, correction requests and new work together. Compatibility links lead to the applicable installed or project check. The settings page keeps permission evidence, version history and model defaults available in expandable sections. | The existing application rendered these routes and approval forms in disposable HTTP tests. The maintained suite also exercises permission checks, repository verification, approval and evidence preservation. Practical comprehension and genuine specialist output remain owner verification tasks. |

## Dependencies and compatibility

The Factory uses the Python standard library for Word, text and image retention, and established local Poppler utilities for PDFs. PDF processing also requires Bubblewrap and `prlimit` from util-linux on the Factory host. It runs in a bounded isolated process with the supplied PDF mounted read-only and no command networking or access to the project or user home. The fixture run used Poppler 22.02.0, Bubblewrap 0.6.1 and util-linux 2.37.2. No Python dependency was added and no network installation was needed.

Original files, extracted text and supplied visuals are bound to invocation approvals by their hashes. The browser continues to use the existing local origin, session and CSRF controls. Repository snapshots, protected-work checks, fixed specialist authority and invocation approvals still apply. The native attachment transport changed the compatibility fingerprint. After the owner loads the updated code, reverify and accept the installed Codex contract and applicable project write profiles. Reports and earlier approvals remain historical evidence.

## Remaining limits

- Each upload allows up to eight documents, 8 MB per file and 12 MB in total. The PDF path extracts layout text for up to 60 pages and renders up to 20 pages per document. Unavailable or omitted pages and invocation evidence limits are called out. Scans are interpreted through attached page images. Offline OCR is outside this implementation.
- Word imports extract document structure and supported embedded PNG/JPEG images. Exact Word pagination, unsupported drawings and embedded objects may require consulting the original. Invalid or encrypted inputs can fail import with a local error.
- A running invocation retains its approved inputs and holds the controller lock. New correction requests can be recorded when it stops. An ordinary request authorises work within the existing reviewed outcome and source scope. A material departure remains a Manager decision.
- The fixtures verify the controller, HTTP interface, document conversion, approval flow and evidence. They use trusted fake specialist responses. The quality of real PDF interpretation, explanations and engineering decisions remains to be verified in owner-authorised work.

## Regression result

The maintained command completed in the existing development environment.

```bash
NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -m pytest -q
```

**Result:** 272 passed in 211.76 seconds. One existing Starlette TestClient deprecation warning was reported. The full run used the approved unsandboxed command so the local HTTP and Bubblewrap tests could execute. The three focused fixture scenarios also passed. Python compilation and the JavaScript syntax check passed.

No genuine Factory specialist was invoked. The existing Factory Test repository, activity and historical evidence were left untouched. The owner’s running application was not stopped, restarted or replaced. No development changes were committed, pushed, merged or deployed.

## Practical owner verification

1. After loading the update and accepting the applicable compatibility assessments, register a disposable project with a Word design brief. Commission separate planning activities with equivalent Word, PDF and Markdown requirements. Include a scanned or graphical PDF. Inspect the document names, interpretation notices and planning assessment. Download the originals from the project and activity to confirm they remain available.
2. In an implemented disposable activity, add a Word document or annotated screenshot. Use **Try it** to observe the current behaviour. Use **Request a correction** to describe a visible or functional issue without source paths. Approve the correction and independent verification. Repeat the practical check and inspect the source references in **Inspect it**. Confirm that planning did not repeat.
3. From that activity, use **Commission a new activity** for a different feature. Give the new activity its own outcome and documents. Confirm that its first step is assessment and planning and that the earlier activity, its reports and its decisions remain accessible.
4. Open an engineering report and ask why a decision was made. Select the report revision and add the section, finding or source reference. Check that the question preview shows the intended scope and that cancelling starts no invocation. Approve one explanation, ask a follow-up and confirm the engineering stage and findings stay the same.
5. On the existing-project scenario, compare the commit and working-tree evidence before and after the correction. Verify that unrelated owner work remains and that a request requiring new objectives or authority produces a recommendation for review before any such changes are made.
