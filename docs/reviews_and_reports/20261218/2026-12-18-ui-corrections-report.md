# UI-01 / UI-02 implementation report

Implemented the two bounded UI corrections using the existing Jinja templates, stylesheet and vanilla JavaScript. No dependencies or controller/workflow changes.

## Causes and corrections

- **UI-01:** The native `details` disclosure was the only dismissal mechanism: no outside-click or Escape handling existed. Its absolutely positioned grid menu also lacked an explicit closed-state visibility rule. Retained native summary toggling, added the closed-state rule and shared outside-click/Escape dismissal for More actions and the invocation-settings popover. Escape restores summary focus; selecting a menu action closes the menu while the existing dialog opens. The menu action list is unchanged.
- **UI-02:** A generic approval H1 dominated the actual action H2; lengthy objective/direction content appeared before authorization, and stage/result emphasis was weak. Promoted the specific action to H1 for specialist and local-operation approvals, removed duplicate headings, placed authorization before expandable supporting context, and retained visible authority, findings, outputs, validation and warnings. Applied the existing purple/blue/amber/green palette to current decisions, stages and execution results, with distinct primary controls and responsive summary spacing. All three workflows share these templates and semantics.

## Changed files

- `src/engineering_harness/ui/static/factory.js`: shared popover dismissal only.
- `src/engineering_harness/ui/static/factory.css`: closed-state visibility, menu positioning, decision/stage/result emphasis and responsive approval layout.
- `src/engineering_harness/ui/templates/activity.html`: emphasized next decision and execution summaries.
- `src/engineering_harness/ui/templates/preview.html`: specific action heading and approval/context hierarchy; existing form fields and actions retained.
- `tests/test_ui_refinement.py`: updated hierarchy assertion and three workflow cases checking heading, preserved approval inputs, unchanged state and request digest.
- This report.

## Actual verification

From the repository root, using the existing virtual environment:

```sh
.venv/bin/python -m pytest -q tests/test_ui.py tests/test_ui_refinement.py tests/test_manager_usability.py tests/test_oa15_26.py
```

**74 passed in 95.54 seconds.** One existing Starlette/httpx deprecation warning. The sandboxed attempt stalled and was interrupted; the reported passing run used approved execution outside that sandbox. Tests used disposable local fixtures and scripted providers only.

**Actual browser verification:** Headless Chrome 151.0.7922.108, driven through its local DevTools interface using installed Node, against a separate disposable fixture server on `127.0.0.1:18765`. Checked engineering, documentation and operational-guidance activity pages plus server-rendered approval snapshots at 1440 × 1000 and 390 × 1000 viewports. No browser packages were installed and no browser infrastructure was added to the application.

Passed repeated mouse open/close/reopen, outside dismissal, Enter and Space toggling, Tab access to menu actions, Escape closure and focus restoration, existing menu action opening its dialog, and invocation-settings Escape dismissal. Dismissal/dialog checks produced **zero POST requests**. All three approval headings identified the specific action; objective disclosures expanded/collapsed; approval fields remained available; primary and secondary controls had distinct styling; no page-level horizontal overflow occurred. Inspected full-page desktop approval and narrow activity screenshots directly. The initial browser-driver attempts required correcting the fixture server's allowed port and supplying complete native keyboard events; those failed attempts are not counted as passes.

Scratch evidence (temporary, outside the deliverable): `/tmp/factory-ui-check-server.py`, `/tmp/factory-ui-browser-check.mjs`, `/tmp/factory-ui-{activity,approval}-{1440,390}.png`. These scripts reproduce the disposable browser walkthrough while the installed local tools remain available. Final `git diff --check` passed.

## Limits and operational handover

Browser evidence covers this installed Chrome and the two viewport widths, not other browsers, assistive technologies or genuine specialist execution. Approval pages in the browser walkthrough were fixture snapshots rendered by the actual preview endpoint; HTTP preview/approval behavior was exercised by the maintained regression tests. No operational activity or Beyond the Interface record was edited. No existing application service was stopped or restarted. No commit, push or deployment was performed. An already-running UI process may require an owner-performed restart and browser refresh to load the changed application resources.
