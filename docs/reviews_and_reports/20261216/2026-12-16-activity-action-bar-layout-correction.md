# Activity action bar layout correction

16 December 2026 · Presentation only · Real execution disabled

The persistent activity bar now groups stage/status, provider/invocation settings, and owner actions/history separately. Consistent spacing, aligned labels and equal-height controls replace the crowded wrapping row. The primary action retains its existing prominence; secondary actions have their own separated group.

Invocation settings remain collapsed by default, with effective model/reasoning in the summary. Expanded overrides use equal-width columns, concise inheritance information and a short explanation that overrides apply once. On phones the override fields stack; the bar's groups wrap without horizontal overflow. The bounded settings popover does not increase the desktop sticky bar's height. Branding, colours and existing sticky offsets are retained.

Changed files:

- `src/engineering_harness/ui/templates/activity.html`: grouped markup and an explicitly associated Preview submit button for the existing invocation form.
- `src/engineering_harness/ui/static/factory.css`: scoped action bar, disclosure, alignment and responsive styles.
- `tests/test_ui_refinement.py`: updated the existing inheritance-display assertion for the revised wording.

Provider options, field names, inherited defaults, CSRF, preview route and all existing action conditions remain intact. Controller, JavaScript, execution readiness, approval bindings, tickets and workflow source were not changed. Real Codex remains disabled; no live invocation or registered repository modification occurred.

## Verification

Final maintained check, from `engineering-harness`:

```bash
env NODE_BINARY=/snap/node/current/bin/node .venv/bin/python -B -m pytest -q \
  tests/test_ui_refinement.py tests/test_ui_documents.py \
  -p no:cacheprovider --basetemp=/tmp/n3-action-bar-final-complete --tb=short
```

**27 passed in 15.62 seconds**, no skips. Coverage includes configuration inheritance, bound worker payload, forged approval fields, ticket replay/staleness, progress/cancellation, document views and terminal lifecycle presentation. An intermediate repeat was terminated with exit 143; the final command above completed successfully.

Installed Chrome 151 rendered disposable local activity fixtures in six scenarios: 1440 pixels collapsed/expanded, and 1024, 650, 390 and 320 pixels expanded. Actual DOM and screenshot checks passed default collapse, inherited summary, form association/submission with provider/model/reasoning/CSRF, secondary dialog opening/closing and history expansion. Submissions were intercepted in the disposable page; no live HTTP mutation occurred.

Geometry assertions passed viewport bounds, equal override widths/heights, two-column alignment, phone stacking and sticky offsets (78 pixels on desktop, 0 on narrow screens). Expanding settings preserved the desktop bar's approximately 90-pixel height. Screenshots were visually inspected. Evidence and temporary browser drivers remain under `/tmp/n3-action-bar-browser/`, `/tmp/n3_action_bar_verify.py` and `/tmp/n3_action_bar_cdp.py`.

The command sandbox initially blocked Chrome startup. Browser verification used an isolated profile in approved ordinary-host execution, without disabling Chrome's sandbox. Static rendering and interaction checks do not replace the separately outstanding complete HTTP middleware acceptance.

## Owner check

Refresh an awaiting activity, using a hard refresh if assets are cached. Confirm the three groups, then expand Invocation settings and compare the aligned overrides. Resize the window and scroll a report to check wrapping and sticky access. Close the disclosure and check Preview, More actions and Activity history. Restricted Codex must still be labelled inspection-only/disabled; no real invocation is needed to verify this correction.
