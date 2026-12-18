'use strict';
// A rendered form preview replaces the document in the same window.
// Keep each initialization local so new controls retain their enhancements.
(() => {
for (const button of document.querySelectorAll('[data-copy-command]')) {
  button.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(button.dataset.copyCommand); button.textContent = 'Copied'; }
    catch (error) { button.textContent = 'Select and copy the command above'; }
  });
}
const formatDuration = (value, active = true) => {
  if (value == null) return 'Unavailable';
  if (!active) return Number(value).toFixed(1) + 's';
  const total = Math.max(0, Math.round(Number(value)));
  return total >= 60 ? Math.floor(total / 60) + 'm ' + total % 60 + 's' : total + 's';
};
const formatToken = (value, active = true) => value == null ? (active ? 'Pending' : 'Unavailable') : Number(value).toLocaleString();

// Progressive enhancement: retain the original form and entered values on error.
// Capture the submitter before disabling buttons, including external action-bar buttons.
function enhanceForms(root = document) {
for (const form of root.querySelectorAll('form[method="post"]')) {
  if (form.dataset.enhanced) continue;
  form.dataset.enhanced = 'true';
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (form.dataset.submitting === 'true') return;
    const formData = new FormData(form, event.submitter);
    const attachment = form.querySelector('[data-attachment]');
    const uploads = [...(attachment?.files || [])];
    if (attachment?.files) formData.delete('upload');
    const body = new URLSearchParams(formData);
    const action = form.getAttribute('action') || location.pathname;
    const operation = body.get('action') || '';
    const message = form.dataset.loading || (action.endsWith('/verify') ? 'Verifying compatibility…' :
      action.endsWith('/preview') ? 'Preparing preview…' :
      action.endsWith('/approve') ? 'Starting invocation…' :
      action.endsWith('/cancel') ? 'Cancelling invocation…' :
      action.endsWith('/settings') || operation === 'validation' ? 'Saving settings…' : 'Recording decision…');
    const buttons = [...form.elements].filter(node => node.tagName === 'BUTTON' || ['submit', 'image'].includes(node.type));
    const disabled = buttons.map(button => button.disabled);
    const feedback = form.querySelector('[data-action-feedback]') || document.createElement('p');
    feedback.dataset.actionFeedback = '';
    feedback.setAttribute('role', 'status');
    feedback.className = 'action-feedback loading';
    feedback.textContent = message;
    form.append(feedback);
    form.dataset.submitting = 'true';
    form.setAttribute('aria-busy', 'true');
    buttons.forEach(button => { button.disabled = true; });
    try {
      if (uploads.length) {
        const total = uploads.reduce((size, file) => size + file.size, 0);
        if (uploads.length > 8 || total > 12000000 || uploads.some(file => file.size > 8000000)) {
          throw new Error('Choose up to eight documents, at most 8 MB each and 12 MB together.');
        }
        feedback.textContent = 'Importing documents…';
        const documents = await Promise.all(uploads.map(file => new Promise((resolve, reject) => {
          const reader = new FileReader();
          reader.onload = () => resolve({name: file.name, data: reader.result.split(',', 2)[1].replace(/\+/g, '-').replace(/\//g, '_')});
          reader.onerror = () => reject(new Error('A local file could not be read.'));
          reader.readAsDataURL(file);
        })));
        body.set('documents', JSON.stringify(documents));
      }
      const response = await fetch(action, {method: 'POST', body, credentials: 'same-origin'});
      const html = await response.text();
      if (!response.ok) {
        const errorPage = new DOMParser().parseFromString(html, 'text/html');
        const detail = errorPage.querySelector('[role="alert"], .alert') || errorPage.querySelector('main') || errorPage.body;
        throw new Error(detail?.textContent.trim().slice(0, 2000) || 'The action could not be completed. Review the current state before trying again.');
      }
      if (response.redirected) {
        if (form.closest('[data-configuration-content]')) sessionStorage.setItem('factory-configuration-scroll', String(scrollY));
        location.assign(response.url); return;
      }
      // Same-origin server-rendered preview; preserve its normal scripts and CSP.
      document.open(); document.write(html); document.close();
    } catch (error) {
      feedback.className = 'action-feedback';
      feedback.setAttribute('role', 'alert');
      feedback.textContent = error instanceof TypeError ? 'Connection failed. Inspect activity state before resubmitting; the action may have been recorded.' :
        error.message || 'The action could not be completed. Inspect activity state before resubmitting.';
      form.dataset.submitting = 'false';
      form.removeAttribute('aria-busy');
      buttons.forEach((button, index) => { button.disabled = disabled[index]; });
    }
  });
}
}
enhanceForms();
for (const input of document.querySelectorAll('[data-load]')) {
  input.addEventListener('change', async () => {
    const file = input.files[0];
    if (!file) return;
    if (file.size > 1000000) { alert('Choose a Markdown file under 1 MB.'); return; }
    document.getElementById(input.dataset.load).value = await file.text();
  });
}
if (document.querySelector('[data-refresh]')) setTimeout(() => location.reload(), 1500);

for (const trigger of document.querySelectorAll('[data-dialog]')) {
  trigger.addEventListener('click', () => {
    const dialog = document.getElementById(trigger.dataset.dialog);
    dialog.showModal();
  });
}
for (const close of document.querySelectorAll('[data-close]')) {
  close.addEventListener('click', () => close.closest('dialog').close());
}
for (const trigger of document.querySelectorAll('[data-expand]')) {
  trigger.addEventListener('click', () => { document.getElementById(trigger.dataset.expand).open = true; });
}
// Keep native summary mouse/keyboard toggling; dismiss only transient popovers.
for (const popover of document.querySelectorAll('.more-actions, .invocation-config')) {
  document.addEventListener('click', event => {
    if (!popover.open) return;
    if (!popover.contains(event.target) || event.target.closest('.menu button, .menu a')) {
      popover.open = false;
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape' || !popover.open) return;
    event.preventDefault();
    popover.open = false;
    popover.querySelector('summary').focus();
  });
}
const tabs = [...document.querySelectorAll('[data-tab]')];
function selectTab(tab) {
  for (const other of tabs) {
    const selected = other === tab;
    other.setAttribute('aria-selected', String(selected));
    other.tabIndex = selected ? 0 : -1;
    document.getElementById(other.dataset.tab).hidden = !selected;
  }
}
for (const [index, tab] of tabs.entries()) {
  tab.addEventListener('click', () => selectTab(tab));
  tab.addEventListener('keydown', event => {
    if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
    event.preventDefault();
    const next = event.key === 'Home' ? tabs[0] : event.key === 'End' ? tabs[tabs.length-1] : tabs[(index + (event.key === 'ArrowRight' ? 1 : tabs.length-1)) % tabs.length];
    selectTab(next); next.focus();
  });
}

for (const trigger of document.querySelectorAll('[data-tab-target]')) {
  trigger.addEventListener('click', () => {
    const tab = tabs.find(item => item.dataset.tab === trigger.dataset.tabTarget);
    if (tab) selectTab(tab);
  });
}

// Browser preference affects presentation only; the server binds each preview.
for (const select of document.querySelectorAll('[data-provider-key]')) {
  const key = 'factory-provider:' + select.dataset.providerKey;
  try {
    const stored = localStorage.getItem(key);
    if (['codex', 'simulated'].includes(stored)) select.value = stored;
  } catch (error) { /* Use the server's last-run selection if storage is unavailable. */ }
  const update = () => {
    const unavailable = select.value === 'codex' && select.dataset.codexAvailable !== 'true';
    const notice = select.closest('form').querySelector('[data-provider-status]');
    if (notice) notice.hidden = !unavailable;
    const submit = document.querySelector('[data-provider-submit]');
    if (submit) submit.disabled = unavailable || select.closest('form').dataset?.submitting === 'true';
    const mode = document.querySelector('[data-provider-mode]');
    if (mode) mode.textContent = 'LOCAL · ' + (select.value === 'codex' ? 'CODEX' : 'SIMULATED');
    try { localStorage.setItem(key, select.value); } catch (error) { /* Preference only. */ }
  };
  select.addEventListener('change', update);
  select.closest('form').addEventListener('submit', update);
  update();
}

// The clock is independent of request success; retained events survive a failed poll.
for (const elapsed of document.querySelectorAll('[data-elapsed]')) {
  if (!document.querySelector('[data-progress]')) continue;
  const started = Date.parse(elapsed.dataset.started);
  if (!Number.isFinite(started)) continue;
  setInterval(() => { elapsed.textContent = formatDuration(Math.max(0, (Date.now() - started) / 1000)); }, 1000);
}

// Read-only polling does not acquire the execution-held controller guard.
for (const panel of document.querySelectorAll('[data-progress]')) {
  const poll = async () => {
    try {
      const response = await fetch(panel.dataset.progress, {credentials: 'same-origin', signal: AbortSignal.timeout(10000)});
      if (!response.ok) throw new Error('Progress unavailable; retrying.');
      const info = await response.json();
      if (!info || typeof info.status !== 'string') throw new Error('Invalid progress response');
      if (info.status === 'interrupted' && info.workflow_status === 'running') {
        const headline = document.querySelector('[data-primary-execution]');
        if (headline) headline.textContent = 'Execution status needs verification';
        const status = panel.querySelector('[data-poll-status]');
        if (status) status.textContent = info.observation + ' Use Check interrupted run; no recovery has been performed.';
        return;
      }
      if (!['running', 'starting', 'finalising'].includes(info.status)) { location.assign(panel.dataset.progress.replace(/\/progress$/, '')); return; }
      const headline = document.querySelector('[data-primary-execution]');
      if (headline) headline.textContent = info.cancellation_requested ? 'Cancellation requested · termination pending' :
        info.status === 'starting' ? 'Preparing authorized invocation' : info.status === 'finalising' ? 'Verifying invocation results' : 'Authorized invocation in progress';
      const execution = info.execution || {};
      const usage = execution.usage || {};
      const human = value => String(value ?? 'Unknown').replace(/[-_.]/g, ' ');
      const time = value => value ? new Date(value).toLocaleString() : 'Unknown';
      const fields = {
        specialist: human(info.role), status: human(info.status),
        requested_model: info.requested_model, requested_reasoning: info.requested_reasoning,
        reported_model: execution.reported_model, reported_reasoning: execution.reported_reasoning,
        started: time(info.started), finished: time(info.finished), elapsed_seconds: formatDuration(info.elapsed_seconds),
        input_tokens: formatToken(usage.input_tokens), cached_input_tokens: formatToken(usage.cached_input_tokens), output_tokens: formatToken(usage.output_tokens),
        specialist_outcome: human(info.specialist_outcome), outcome: human(info.transport_outcome ?? execution.outcome),
        failure_reason: info.failure_reason || (info.status === 'blocked' ? 'Unknown' : 'None reported'),
        repository_changes: Array.isArray(info.changed_paths) ? info.changed_paths.join(', ') || 'No repository changes recorded' : 'Verification pending or unavailable'
      };
      for (const [field, value] of Object.entries(fields)) {
        const node = panel.querySelector('[data-execution-field="' + field + '"]');
        if (node) node.textContent = value === '' || value == null ? 'Unknown' : String(value);
      }
      const events = panel.querySelector('[data-execution-events]');
      if (events) {
        // Projected events are immutable; reuse their nodes, including open output.
        const retained = [...events.children];
        const entries = (execution.events || []).slice(-40).map(event => {
          const key = JSON.stringify([event.type, event.item_id || '', event.seconds]);
          const index = retained.findIndex(node => node.dataset.eventKey && JSON.stringify(JSON.parse(node.dataset.eventKey)) === key);
          if (index >= 0) return retained.splice(index, 1)[0];
          const li = document.createElement('li');
          li.dataset.eventKey = key;
          li.textContent = human(event.type) + (event.item_type ? ' · ' + human(event.item_type) : '') + ' · +' + formatDuration(event.seconds)
            + (event.exit_code != null ? ' · exit ' + event.exit_code : '')
            + (event.duration_seconds != null ? ' · duration ' + formatDuration(event.duration_seconds) : '');
          if (event.error || ['error', 'turn.failed'].includes(event.type)) {
            const error = event.error || {};
            const note = document.createElement('p');
            note.textContent = 'Native error · provider terminal: ' + (error.terminal ?? 'Unknown')
              + '. An error report alone does not establish process termination.';
            const message = document.createElement('pre');
            message.textContent = error.message || 'No error description retained or supplied.';
            li.append(note, message);
            for (const [field, value] of Object.entries(error)) {
              if (['message', 'terminal'].includes(field)) continue;
              const detail = document.createElement('span'); detail.textContent = field + ': ' + value + ' '; li.append(detail);
            }
          }
          if (event.command) { const pre = document.createElement('pre'); pre.textContent = event.command; li.append(pre); }
          if (event.aggregated_output) {
            const details = document.createElement('details'); const summary = document.createElement('summary');
            summary.textContent = 'Command output (bounded)'; const pre = document.createElement('pre');
            pre.textContent = event.aggregated_output; details.append(summary, pre); li.append(details);
          }
          return li;
        });
        if (!entries.length) { const li = document.createElement('li'); li.textContent = 'No execution events available yet.'; entries.push(li); }
        if (entries.length !== events.children.length || entries.some((entry, index) => entry !== events.children[index])) {
          events.replaceChildren(...entries);
        }
      }
      const raw = panel.querySelector('[data-execution-raw]');
      if (raw) raw.textContent = JSON.stringify(execution, null, 2);
      const status = panel.querySelector('[data-poll-status]');
      if (status) status.textContent = '';
    } catch (error) {
      const status = panel.querySelector('[data-poll-status]');
      if (status) status.textContent = 'Progress unavailable; retrying. Last received events and metadata are retained.';
    }
    setTimeout(poll, 1500);
  };
  setTimeout(poll, 1500);
}

// Only pristine guidance or an empty new request may change with work type.
for (const editor of document.querySelectorAll('[data-request-editor]')) {
  const form = editor.closest('form');
  const kind = form.querySelector('[data-request-kind]');
  let previous = editor.defaultValue;
  let edited = editor.value !== previous;
  editor.addEventListener('input', () => { edited = true; });
  kind.addEventListener('change', () => {
    const template = [...form.querySelectorAll('[data-request-template]')].find(node => node.dataset.requestTemplate === kind.value);
    if (!template || (edited && editor.value.trim())) return;
    if (editor.value.trim() && editor.value !== previous) return;
    editor.value = template.content.textContent;
    previous = editor.value;
    edited = false;
  });
}
// Project forms are shared by the full settings page and this contextual dialog.
const projectDialog = document.querySelector('#project-configuration');
async function openProjectConfiguration(section = 'development-environment') {
  if (!projectDialog) return;
  const body = projectDialog.querySelector('[data-configuration-body]');
  body.textContent = 'Loading project settings…';
  if (!projectDialog.open) projectDialog.showModal();
  try {
    const response = await fetch(projectDialog.dataset.configurationUrl, {credentials:'same-origin'});
    if (!response.ok) throw new Error('Project settings could not be loaded. Close and use Project settings.');
    body.innerHTML = await response.text();
    enhanceForms(body);
    structuredEnvironment(body);
    body.querySelector('#' + section)?.scrollIntoView({block:'start'});
  } catch (error) { body.textContent = error.message; }
}
for (const trigger of document.querySelectorAll('[data-project-panel]')) {
  trigger.addEventListener('click', event => {
    if (!projectDialog) return;
    event.preventDefault();
    sessionStorage.setItem('factory-configuration-focus', trigger.id || 'project-environment-button');
    sessionStorage.setItem('factory-configuration-scroll', String(scrollY));
    openProjectConfiguration(trigger.dataset.projectPanel);
  });
}
if (projectDialog) {
  projectDialog.addEventListener('close', () => {
    const url = new URL(location.href); url.searchParams.delete('configuration'); history.replaceState(null,'',url);
    const y = sessionStorage.getItem('factory-configuration-scroll');
    if (y != null) scrollTo(0,Number(y));
    document.getElementById(sessionStorage.getItem('factory-configuration-focus') || 'project-environment-button')?.focus({preventScroll:true});
  });
  if (new URL(location.href).searchParams.get('configuration') === 'open') openProjectConfiguration();
}
function structuredEnvironment(root = document) {
  for (const original of root.querySelectorAll('[data-resource-rows]')) {
    if (original.dataset.enhanced) continue;
    original.dataset.enhanced = 'true';
    const variables = original.name === 'variables';
    let entries;
    try { entries = variables ? Object.entries(JSON.parse(original.value)) : original.value.split('\n').filter(Boolean).map(v=>['',v]); }
    catch (_) { continue; }
    const editor = document.createElement('div'); editor.className='resource-rows';
    const rows = document.createElement('div'); editor.append(rows);
    const sync = () => { const pairs=[...rows.children].map(row=>[...row.querySelectorAll('input')].map(i=>i.value.trim()));
      original.value = variables ? JSON.stringify(Object.fromEntries(pairs.filter(p=>p[0] && p[1])),null,2) : pairs.map(p=>p[0]).filter(Boolean).join('\n'); };
    const addRow = (key='',value='') => {
      const row=document.createElement('div'); row.className='resource-row';
      for (const [label,text] of (variables ? [['Resource variable',key],['Canonical resource path',value]] : [['Canonical path',value]])) {
        const field=document.createElement('input'); field.type='text';field.value=text;field.setAttribute('aria-label',label);field.addEventListener('input',sync);row.append(field);
      }
      const remove=document.createElement('button');remove.type='button';remove.textContent='Remove';remove.addEventListener('click',()=>{row.remove();sync();});row.append(remove);rows.append(row);
    };
    entries.forEach(pair=>addRow(...pair));
    const add=document.createElement('button');add.type='button';add.textContent=variables?'Add resource variable':'Add path';add.addEventListener('click',()=>addRow());editor.append(add);
    original.hidden=true; original.after(editor);
  }
}
structuredEnvironment();
})();
