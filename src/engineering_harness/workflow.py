"""Shared application service used by the CLI and future UI.

The controller, not an agent or YAML file, owns authority and state transitions.
"""
from __future__ import annotations
from pathlib import Path
import copy
import difflib
import os
import tempfile
import time
import threading
from contextlib import contextmanager
from .storage import (HarnessError, identifier, relative_path, safe_path, private_root, lock, now, uid,
                      digest, sha, read_text, read_json, write_json, write_text, lock_busy)
from .repository import (snapshot, apply_fixture_changes, fixture_required, FIXTURE, validate_changes,
                         project_root, directory_identity, ENVIRONMENT_DIRS, candidate_changes, prepare_git,
                         accepted_commit, git_read, deliver_document_files)
from .process import load_process, CONTRACTS, WORKFLOWS
from .backends import validate_result, CodexBackend, load_backend as disabled_load_backend
from .repository import codex_repository, direct_snapshot, direct_evidence, direct_diff, observed_changes
from .execution import same_process, terminate_supervisor, process_identity
from .documents import document_inputs, encoded_documents, local_documents, prepare_documents, retain_documents
from .documents import document_body, PROVENANCE_MARKERS
from .manager import ACTION_GUIDANCE, OPERATIONAL_HELP, manager_request

GROUPS = {"engineering": "activities", "documentation": "documentation", "operational-guidance": "operations"}
BLOCKERS = {"blocker", "regression"}
FINAL = {"closed", "abandoned"}
HYGIENE_OBJECTIVE = "Assess codebase hygiene across the registered project and recommend only evidence-backed improvements."
NATIVE_NOTICE = 'Codex requires a registered engineering, documentation or operational-guidance activity, its fixed specialist role and explicit approval of each invocation.'
RESPONSE_DIAGNOSTIC_FILES = ('response-diagnostics.json', 'final-response.bin', 'native-diagnostics.json')
RUN_ARTIFACTS = ('execution.json','outcome.json','changes.json','repository-after.json','result.json','changes.diff','cumulative.diff','failure.txt','request.json')


def recoverable_failure(controller, execution):
    """Failure kinds eligible for consideration; provenance and safety are separate checks."""
    return (controller in {'invalid-response', 'specialist-contract-violation'}
            or controller == 'provider-or-transport' and execution.get('outcome') in {
                'cancelled', 'timeout', 'provider-failure', 'transport-failure', 'unexpected-exit',
                'authentication', 'configuration', 'configuration-mismatch', 'invalid-events',
                'incomplete-events', 'output-limit'})


def require_native_workflow(request, home):
    key = request.get('activity', ())
    stage = request.get('stage')
    if (len(key) != 3 or key[1] not in WORKFLOWS
            or stage not in (WORKFLOWS[key[1]][1] + (['clarification'] if key[1] == 'engineering' else []))
            or (request.get('role'), request.get('authority')) != CONTRACTS[stage][:2]):
        raise HarnessError(NATIVE_NOTICE)
    project, kind, activity = map(identifier, key)
    base = Path(home)
    profile = read_json(safe_path(base, f'projects/{project}/project.json'))
    state = read_json(safe_path(base, f'projects/{project}/{GROUPS[kind]}/{activity}/state.json'))
    repo = None if kind == 'operational-guidance' else str(codex_repository(profile))
    working_directory = "/" if repo is None else repo
    if ((profile.get('id'), state.get('project'), state.get('kind'), state.get('id')) != (project, *key)
            or (stage != 'clarification' and stage != state['stage'])
            or request.get('purpose') != state.get('purpose')
            or request.get('repo') != repo
            or request.get('working_directory', working_directory) != working_directory
            or (repo is None and request.get('dependency_reads'))):
        raise HarnessError(NATIVE_NOTICE)


class RestrictedCodexBackend(CodexBackend):
    """Owner-authorised dispatch guard; reviewed native adapter stays unchanged."""
    name = 'codex-restricted'

    def prepare(self, request, home, transport, *, approved_policy=None):
        require_native_workflow(request, home)
        target = None
        if request['authority'] == 'scoped-write':
            from .compatibility import require_target_write_accepted
            target = require_target_write_accepted(home, request['repo'])
        execution = super().prepare(request, home, transport, approved_policy=approved_policy)
        execution.update(guard='registered-workflow', target_write_acceptance=target)
        return execution

    def run(self, request):
        self.execution = {'outcome': 'disabled', 'cleanup_complete': True,
                          'process_started': False, 'usage': None}
        effective = request.get('execution', {})
        home = effective.get('compatibility', {}).get('home')
        if not home:
            raise HarnessError(NATIVE_NOTICE)
        require_native_workflow(request, home)
        project, kind, activity = request['activity']
        state = read_json(safe_path(Path(home), f'projects/{project}/{GROUPS[kind]}/{activity}/state.json'))
        run = state.get('active_run')
        if (state['status'] != 'running' or not run
                or not any(d.get('run') == run and d.get('request') == request['digest'] for d in state['decisions'])
                or digest({k: v for k, v in request.items() if k != 'digest'}) != request['digest']
                or Path(effective['transport']).parent.name != run):
            raise HarnessError('Native execution requires a current, recorded invocation approval')
        if request['authority'] == 'scoped-write':
            from .compatibility import require_target_write_accepted
            if require_target_write_accepted(home, request['repo']) != effective.get('target_write_acceptance'):
                raise HarnessError('Target write-profile acceptance changed after approval')
        return self._transport(request)


def load_backend(name, script=None, overrides=None):
    backend = disabled_load_backend(name, script, overrides)
    return RestrictedCodexBackend(overrides=overrides) if name == 'codex' else backend


def overlaps(a, b):
    return a == b or a in b.parents or b in a.parents


def unresolved(state):
    return [f for f in state["findings"] if f["status"] == "open" and f["kind"] in BLOCKERS
            and not manager_disposed(f)]


def manager_disposed(finding):
    return (finding['status'] == 'open' and finding['decision'] in {'reject', 'defer', 'accept-risk'}
            and finding.get('blocking_addressed') is True and bool(finding.get('reason', '').strip()))


def plan_accepted(state):
    """Eligibility includes an explicit bypass; independent assurance stays distinct."""
    return bool(state.get('plan_reviewed') or (state.get('plan_review_disposition') == 'skipped-by-manager'
                                              and state.get('plan_binding')))


def finding_status(f):
    if f["status"] == "resolved":
        return "resolved"
    if manager_disposed(f):
        return 'Manager-disposed (' + f['decision'] + '; not independently resolved)'
    return {"pending": "pending", "approve": "approved", "reject": "rejected", "defer": "deferred"}.get(f["decision"], f["status"])


def active_finding(f):
    return f["status"] == "open" and f["decision"] == "approve" and correction_available(f)


def correction_available(f):
    return f["kind"] not in {"unrelated", "optional"} and not f.get('correction_block')


def correction_decisions_pending(state):
    return any(f['status'] == 'open' and (active_finding(f) or (
        f['decision'] == 'pending' and (state.get('purpose') != 'hygiene' or correction_available(f))
    )) for f in state['findings'])


def direct_correction(finding):
    return finding.get('direct_correction', False)


def unresolved_direct_corrections(state):
    return [finding for finding in state['findings'] if direct_correction(finding) and active_finding(finding)]


def engineering_path(path):
    parts = relative_path(path).parts
    return not any(part in {*ENVIRONMENT_DIRS, FIXTURE} for part in parts)


def in_scope(path, paths, roots):
    return path in paths or any(path.startswith(root + '/') for root in roots)


class Harness:
    def __init__(self, home, process_root):
        self.home = private_root(home)
        self.process_root = Path(process_root).resolve(strict=True)
        self.projects = self.home / "projects"
        self.projects.mkdir(exist_ok=True, mode=0o700)
        self._guard_owner = threading.local()

    @contextmanager
    def guard(self):
        with lock(self.home / "locks" / "controller.lock"):
            self._guard_owner.held = True
            try:
                yield
            finally:
                self._guard_owner.held = False

    def project_dir(self, project):
        p = self.projects / identifier(project)
        if p.is_symlink():
            raise HarnessError("Linked project directories are not supported")
        return p

    def profile(self, project):
        p = read_json(self.project_dir(project) / "project.json")
        if p.get("id") != project or p.get("version") != 1:
            raise HarnessError("Invalid project record")
        return p

    def register(self, project, repo=None, fixture=False, *, documents=()):
        project = identifier(project)
        path = self.project_dir(project)
        if path.exists():
            raise HarnessError("Project already registered")
        root = project_root(repo) if repo else None
        if fixture:
            if root is None:
                raise HarnessError("A fixture requires a repository")
            fixture_required(root)
        if root and (overlaps(root, self.home) or overlaps(root, self.process_root)):
            raise HarnessError("Target repository and harness roots must be disjoint")
        for p in self.list_projects():
            if root and p["repo"] and overlaps(root, Path(p["repo"])):
                raise HarnessError("Repository already registered or overlapping another project")
        prepared = prepare_documents(documents)
        path.mkdir(mode=0o700)
        (path / "context").mkdir(mode=0o700)
        value = {"version": 1, "id": project, "repo": str(root) if root else None, "fixture": fixture,
                 "directory_identity": directory_identity(root) if root else None,
                 "created": now(), "test_commands": [], "model": None, "reasoning": None}
        if prepared:
            value['documents'] = retain_documents(path, prepared)
        write_json(path / "project.json", value)
        return value

    def project_environment(self, project):
        from .configuration import (development_environment, dependency_paths, environment_locations,
                                    environment_resources)
        profile = self.profile(project)
        repo = codex_repository(profile) if profile['repo'] else None
        environment = development_environment(profile.get('development_environment'))
        forbidden = [self.home, self.process_root, *(Path(p['repo']) for p in self.list_projects() if p['repo'])]
        dependencies = dependency_paths(profile.get('dependency_reads', []), repo, Path.home()/'.codex',
                                        self.home/'environment-scratch'/'scratch', forbidden)
        environment_locations(environment, repo, dependencies)
        if not repo and (dependencies or environment['path'] or environment['variables'] or environment['tools']):
            raise HarnessError('Context-only projects receive no development resource grants')
        return {'configuration': environment, 'dependency_reads': dependencies,
                'identities': environment_resources(repo, dependencies, environment)}

    def validate_project_environment(self, project, value, dependencies):
        """The same deterministic resource validator for manual and AI proposals."""
        from .configuration import development_environment
        profile = self.profile(project)
        value = development_environment(value)
        # Validate a prospective profile without changing the saved project.
        from .configuration import dependency_paths, environment_locations, environment_resources
        repo = codex_repository(profile) if profile['repo'] else None
        if not repo:
            raise HarnessError('Development environment requires a repository project')
        forbidden = [self.home, self.process_root, *(Path(p['repo']) for p in self.list_projects() if p['repo'])]
        dependencies = dependency_paths(dependencies, repo, Path.home()/'.codex',
                                        self.home/'environment-scratch'/'scratch', forbidden)
        environment_locations(value, repo, dependencies)
        identities = environment_resources(repo, dependencies, value)
        return {'configuration':value, 'dependency_reads':dependencies, 'identities':identities}

    def save_project_environment(self, project, value, dependencies, expected_revision, reason):
        from .configuration import development_environment
        profile = self.profile(project)
        previous = profile.get('development_environment')
        current_revision = previous['revision'] if previous else 0
        if type(current_revision) is not int or current_revision != expected_revision or not reason.strip():
            raise HarnessError('Current environment revision and Manager reason required')
        value = development_environment({**value, 'revision': expected_revision + 1})
        checked = self.validate_project_environment(project, value, dependencies)
        value, dependencies, identities = checked['configuration'], checked['dependency_reads'], checked['identities']
        record = {'at': now(), 'author': 'Manager', 'reason': reason, 'previous': previous,
                  'previous_dependency_reads': profile.get('dependency_reads', []),
                  'configuration': value, 'dependency_reads': dependencies, 'identities': identities}
        write_json(self.project_dir(project)/'evidence'/'development-environment'/f'{uid()}.json', record)
        profile.update(development_environment=value, dependency_reads=dependencies)
        write_json(self.project_dir(project)/'project.json', profile)
        return record

    def environment_diagnostics(self, project):
        from .compatibility import environment_diagnostics
        return environment_diagnostics(self, project)

    def environment_proposal(self, project, kind, activity, exchange_run):
        root,state = self._command_state(project,kind,activity)
        exchange = next((e for e in state.get('clarifications',[]) if e['run'] == exchange_run),None)
        if not exchange or not exchange.get('environment_proposal') or state.get('reconciliation_required'):
            raise HarnessError('No valid environment proposal is available')
        proposed = exchange['environment_proposal']
        environment = self.project_environment(project)
        if environment['configuration']['revision'] != proposed['revision']:
            raise HarnessError('Environment changed after this proposal; ask again or edit Project environment')
        checked = self.validate_project_environment(project, proposed['configuration'], proposed['dependency_reads'])
        value = {'activity':[project,kind,activity], 'exchange':exchange_run, 'reason':proposed['reason'],
                 'previous':environment, 'proposed':checked,
                 'effect':'Approve these read-only project resources only. Run diagnostics explicitly afterward; no specialist is launched.'}
        return {**value, 'digest':digest(value)}

    def accept_environment_proposal(self, project, kind, activity, exchange_run, expected_digest, reason):
        proposal = self.environment_proposal(project,kind,activity,exchange_run)
        if proposal['digest'] != expected_digest or not reason.strip():
            raise HarnessError('Environment proposal became stale or approval rationale is missing')
        self.save_project_environment(project, proposal['proposed']['configuration'], proposal['proposed']['dependency_reads'],
                                      proposal['previous']['configuration']['revision'], reason)

    def provisioning_preview(self, project, kind, activity, *, resolve=False):
        root, state = self._command_state(project, kind, activity)
        if (kind != 'engineering' or state['status'] not in {'awaiting', 'blocked'}
                or state.get('reconciliation_required') or state.get('git_operation_pending')
                or state['status'] == 'blocked' and not state.get('clarification_request')):
            raise HarnessError('Provisioning continuation requires an awaiting stage or specialist clarification, with recovery complete')
        self._inputs(root, state)
        profile = self.profile(project)
        observed = direct_snapshot(codex_repository(profile))
        before = state.get('expected_native_snapshot') or state['expected_snapshot']
        for field in ('head', 'branch', 'index', 'git_metadata', 'identity'):
            if field in before and before[field] != observed[field]:
                raise HarnessError('Provisioning cannot accept Git or repository identity changes; reconcile separately')
        changes = observed_changes(before, observed)
        environment = self.project_environment(project)
        approved = environment['configuration']['provisioning_files']
        if any(c['path'] not in approved or not engineering_path(c['path'])
               or not in_scope(c['path'], state['scope'], state.get('scope_roots', []))
               or c['path'] in set(state['protected']) - set(state.get('adopted_paths', [])) for c in changes):
            raise HarnessError('Provisioning changes must be explicitly listed, within reviewed scope and outside protected owner work; use revision/reconciliation for other changes')
        process = load_process(self.process_root, kind)['digest']
        if process != state['process_hash']:
            raise HarnessError('Process baseline changed; edit the plan for renewed plan review or use Request revision / replan first')
        request = self.clarification(state)
        requirements = self.human_action_status(project, state)
        resolution_ready = bool(request and request['kind'] == 'human-action' and all(
            s['complete'] for s in requirements['steps'] if s['action'] != 'provisioning'))
        if resolve and not resolution_ready:
            raise HarnessError('Complete the clarification prerequisites before combining resolution with provisioning')
        proposal = {'activity': [project, kind, activity], 'approval_version': state['approval_version'],
                    'request_run': request['run'] if request else None, 'resolve':resolve,
                    'resolution_ready':resolution_ready, 'prerequisites':requirements,
                    'stage': state['stage'], 'repo': profile['repo'], 'repository': observed,
                    'environment': environment, 'changes': changes,
                    'diff': direct_diff(codex_repository(profile)),
                    'contents': {c['path']: read_text(safe_path(codex_repository(profile), c['path']), 1_000_000)
                                 for c in changes if c['after'] is not None},
                    'effect': 'Record human provisioning and retain the current stage, plan and findings. Review compatibility and authorise any specialist separately.'}
        return {**proposal, 'digest': digest(proposal)}

    def confirm_provisioning(self, project, kind, activity, expected_digest, reason, *, resolve=False):
        proposal = self.provisioning_preview(project, kind, activity, resolve=resolve)
        if not reason.strip() or proposal['digest'] != expected_digest:
            raise HarnessError('Provisioning preview became stale or Manager rationale is missing')
        root, state = self._command_state(project, kind, activity)
        path = 'evidence/provisioning-' + uid() + '.json'
        write_json(root/path, {**proposal, 'author': 'Manager', 'reason': reason, 'at': now()})
        state.setdefault('owner_inputs', []).append({'evidence': path, 'reason': reason, 'changes': proposal['changes'],
                                                   'request_run':proposal['request_run']})
        state['expected_native_snapshot'] = proposal['repository']
        state['expected_snapshot'] = self.repo_state(self.profile(project), kind)
        request = self.clarification(state)
        if resolve:
            self._resolve_clarification(state, request, reason)
        elif request:
            state['status'] = 'blocked'
            state['message'] = 'Human provisioning accepted. The clarification remains open; complete its remaining actions and explicitly resolve it. Do not approve provisioning again.'
        else:
            state['status'] = 'awaiting'
            state['message'] = 'Human provisioning recorded; review environment diagnostics and approve continuation separately.'
        state['decisions'].append({'action': 'confirm-provisioning', 'at': now(), 'reason': reason, 'approval': proposal})
        self.event(state, 'provisioning-confirmed', reason=reason, evidence=path)
        self.save(root, state)

    @staticmethod
    def _resolve_clarification(state, origin, text, documents=()):
        entry = {'id':uid(), 'at':now(), 'kind':'clarification-response', 'origin':'Manager',
                 'text':text, 'run':origin['run'], 'stage':origin['stage'], 'handling':'context',
                 'request':origin, 'documents':list(documents), 'resolution':'explicit'}
        state.setdefault('direction', []).append(entry)
        state.setdefault('clarification_responses', []).append(entry)
        state['stage'], state['status'] = origin['stage'], 'awaiting'
        state.pop('clarification_request', None)
        state['message'] = 'Clarification explicitly resolved. Preview and approve the next specialist invocation separately.'
        state['events'].append({'at':entry['at'], 'action':'clarification-responded', **entry})

    def classify_clarification(self, project, kind, activity, value, expected_version, reason):
        root, state = self._command_state(project,kind,activity)
        origin = self.clarification(state)
        if (state['status'] != 'blocked' or not origin or origin.get('structured')
                or state['approval_version'] != expected_version or not reason.strip()
                or state.get('reconciliation_required')):
            raise HarnessError('Only a current legacy clarification may be classified with a Manager reason')
        state['clarification_request'] = {**origin, **manager_request(value), 'structured':True,
            'environment_revision':(self.profile(project).get('development_environment') or {}).get('revision',0)}
        self.event(state,'clarification-classified',run=origin['run'],reason=reason)
        self.save(root,state)

    def resolution_preview(self, project, kind, activity):
        root, state = self._command_state(project,kind,activity)
        origin = self.clarification(state)
        if (state['status'] != 'blocked' or not origin or origin['kind'] != 'human-action'
                or state.get('reconciliation_required') or state.get('git_operation_pending')):
            raise HarnessError('No human-action clarification available for resolution')
        prerequisites = self.human_action_status(project,state)
        if not prerequisites['ready']:
            raise HarnessError('Complete outstanding clarification actions before resolution')
        self._inputs(root,state)
        observed = self.repo_state(self.profile(project),kind)
        native = direct_snapshot(codex_repository(self.profile(project))) if observed else None
        if observed != state['expected_snapshot'] or state.get('expected_native_snapshot') and native != state['expected_native_snapshot']:
            raise HarnessError('Review and accept provisioning changes before resolution')
        value = {'activity':[project,kind,activity], 'approval_version':state['approval_version'],
                 'request':origin, 'prerequisites':prerequisites, 'repository':observed,
                 'environment':self.project_environment(project) if self.profile(project)['repo'] else None,
                 'stage':origin['stage'], 'effect':'Resolve this human-action request, retain the current stage and reviewed work. No specialist is launched.'}
        return {**value,'digest':digest(value)}

    def resolve_clarification(self, project, kind, activity, expected_digest, reason):
        value = self.resolution_preview(project,kind,activity)
        if value['digest'] != expected_digest or not reason.strip():
            raise HarnessError('Resolution became stale or Manager confirmation is missing')
        root,state = self._command_state(project,kind,activity)
        self._resolve_clarification(state,value['request'],reason)
        state['decisions'].append({'at':now(),'action':'resolve-clarification','reason':reason,'approval':value})
        self.save(root,state)

    def list_projects(self):
        return [self.profile(p.name) for p in sorted(self.projects.iterdir()) if p.is_dir() and (p / "project.json").is_file()]

    def activity_dir(self, project, kind, activity):
        if kind not in GROUPS:
            raise HarnessError("Unknown activity type")
        root = self.project_dir(project) / GROUPS[kind] / identifier(activity)
        if root.is_symlink():
            raise HarnessError("Linked activity directories are not supported")
        return root

    def state(self, project, kind, activity):
        """Read an activity. Recovery is an explicit command, never a read effect."""
        root = self.activity_dir(project, kind, activity)
        s = read_json(root / "state.json")
        if (s.get("project"), s.get("kind"), s.get("id"), s.get("version")) != (project, kind, activity, 1):
            raise HarnessError("Invalid activity record")
        return root, s

    def _command_state(self, project, kind, activity):
        root, state = self.state(project, kind, activity)
        if state['status'] == 'running':
            raise HarnessError('Invocation still recorded as running; inspect progress or explicitly check interruption before changing the activity')
        return root, state

    def recover_interrupted(self, project, kind, activity):
        """Caller holds the controller guard, excluding startup and completion."""
        if not getattr(self._guard_owner, 'held', False):
            raise HarnessError('Explicit interruption verification requires the controller guard')
        root, s = self.state(project, kind, activity)
        if s["status"] == "running" and s.get("native_run"):
            run = root / "evidence" / "runs" / s["active_run"]
            process_file = run / "transport" / "process.json"
            if process_file.exists() and same_process(read_json(process_file)):
                raise HarnessError("Execution supervisor remains active; use progress/cancellation before recovery")
            s["reconciliation_required"] = True
            request = read_json(run / "request.json")
            self._observe_native(run, s, request)
            if not any(rec["id"] == s["active_run"] for rec in s["runs"]):
                execution = read_json(run / "execution.json")
                s["runs"].append({"id": s["active_run"], "stage": request["stage"], "role": request["role"],
                                  "provider": request["backend"], "outcome": "interrupted", "seconds": execution.get("seconds"),
                                  "usage": execution.get("usage"), "execution": execution})
        if s["status"] == "running":
            # Only this explicit guarded command may turn an incomplete run into recovery.
            s["status"] = "blocked"
            s["message"] = ("Interrupted native run; inspect preserved source and evidence; explicit owner reconciliation required." if s.get("native_run") else "Interrupted run; inspect its evidence and any application journal before resuming. No automatic retry.")
            s["events"].append({"at": now(), "action": "interrupted", "run": s.get("active_run")})
            self.save(root, s)
        return root, s

    def save(self, root, s):
        s["updated"] = now()
        s["approval_version"] = s.get("approval_version", 0) + 1
        write_json(root / "state.json", s)
        # Derived view only; state.json is authoritative.
        write_json(root / "decisions.json", s["decisions"])

    def event(self, s, action, **data):
        s["events"].append({"at": now(), "action": action, **data})

    def repo_state(self, profile, kind):
        if kind == "operational-guidance":
            return None  # guidance receives only explicitly provided context
        if not profile["repo"]:
            raise HarnessError("Engineering/documentation require a registered repository")
        root = codex_repository(profile)
        if kind == 'documentation' and not (root / '.git').exists():
            raise HarnessError("Documentation activities require an initialised repository")
        return snapshot(root)

    def create(self, project, kind, activity, requirements=None, *, display_name=None, objective=None, documents=(),
               related_activity=None, purpose=None):
        if display_name is not None and (not display_name.strip() or len(display_name) > 160):
            raise HarnessError("Activity name must contain 1–160 characters")
        p = self.profile(project)
        if purpose is not None and (purpose != 'hygiene' or kind != 'engineering'):
            raise HarnessError('A codebase hygiene review requires a registered engineering project')
        related_report = None
        if related_activity:
            if kind != 'engineering' or related_activity == activity:
                raise HarnessError('Select an earlier engineering activity from this project')
            earlier = read_json(safe_path(self.project_dir(project), 'activities/' + identifier(related_activity) + '/state.json'))
            related_report = next((earlier['artifacts'][name] for name in
                                   ('acceptance-review.md', 'review.md', 'implementation-report.md', 'implementation-plan.md')
                                   if name in earlier['artifacts']), None)
        proc = load_process(self.process_root, kind)
        root = self.activity_dir(project, kind, activity)
        if root.exists():
            raise HarnessError("Activity already exists")
        snap = self.repo_state(p, kind)
        text, prepared = self._brief(requirements, objective, documents)
        if purpose == 'hygiene':
            text = f'{HYGIENE_OBJECTIVE}\n\n{text.strip()}' if (text or '').strip() else HYGIENE_OBJECTIVE
        if text is not None and not text.strip():
            raise HarnessError("Requirements document is empty")
        root.mkdir(parents=True, mode=0o700)
        s = {"version": 1, "project": project, "kind": kind, "id": activity, "created": now(),
             "display_name": display_name.strip() if display_name else activity,
             "stage": proc["definition"]["start"], "status": "awaiting" if text else "awaiting-requirements",
             "message": "Review the next proposed action" if text else "Place requirements.md here and seal it",
             "revision": 0, "requirements_hash": None, "process_hash": proc["digest"],
             "baseline": snap, "expected_snapshot": snap, "protected": snap["dirty"] if snap else [],
             "scope": [], "plan_reviewed": False, "plan_binding": None, "findings": [], "artifacts": {},
             "decisions": [], "events": [], "runs": [], "notes": [], "active_run": None, "feedback": []}
        s['initial_draft'] = True
        if purpose == 'hygiene':
            s.update(purpose=purpose, stage='independent-review', message='Review the scope of the read-only hygiene assessment')
        if text:
            self._seal(root, s, text, "Initial requirements")
            if prepared:
                s['documents'] = retain_documents(root, prepared, revision=s['revision'])
        if related_activity:
            # The web and CLI can commission a separate objective with an explicit link.
            s['related_activity'] = related_activity
            if related_report:
                s['related_report'] = related_report
        self.event(s, "created")
        self.save(root, s)
        return root

    @staticmethod
    def _brief(requirements, objective, documents):
        source = Path(requirements) if requirements else None
        if source and source.suffix.lower() not in {'.md', '.txt', ''}:
            documents = [*local_documents([source]), *documents]
            source = None
        elif source and source.suffix.lower() in {'.md', '.txt'}:
            documents = [*local_documents([source]), *documents]
        prepared = prepare_documents(documents)
        text = read_text(source) if source else objective
        if prepared and not (text or '').strip():
            text = 'Use the supplied activity documents as the requirements and clarify any material ambiguity.'
        return text, prepared

    def _seal(self, root, s, text, reason):
        s["revision"] += 1
        data = text.encode()
        path = root / "requirements-history" / f"r{s['revision']:03d}.md"
        if path.exists():
            raise HarnessError("Requirements revision already exists")
        write_text(path, text)
        write_text(root / "requirements.md", text)
        s["requirements_hash"] = sha(data)
        self.event(s, "requirements-draft-saved" if s.get('initial_draft') else "requirements-sealed",
                   revision=s["revision"], reason=reason, sha256=s["requirements_hash"])

    def edit_initial(self, project, kind, activity, text, expected_version, *, documents=(), keep_documents=()):
        root, state = self._command_state(project, kind, activity)
        if (state['approval_version'] != expected_version or state['status'] != 'awaiting'
                or any(d['action'] == 'approve-run' for d in state['decisions'])):
            raise HarnessError('Initial editing requires current, uncommissioned requirements')
        if not text.strip() or len(text.encode()) > 1_000_000:
            raise HarnessError('Requirements must contain 1–1,000,000 bytes')
        current = [d for d in state.get('documents', []) if d['revision'] == state['revision']]
        if set(keep_documents) - {d['id'] for d in current}:
            raise HarnessError('Unknown supporting document')
        prepared = prepare_documents(documents)
        state['initial_draft'] = True
        self._seal(root, state, text, 'Manager edited uncommissioned request')
        state.setdefault('documents', []).extend({**d, 'revision': state['revision']} for d in current if d['id'] in keep_documents)
        state['documents'].extend(retain_documents(root, prepared, revision=state['revision']))
        self.save(root, state)

    def seal(self, project, kind, activity):
        root, s = self._command_state(project, kind, activity)
        if s["status"] != "awaiting-requirements":
            raise HarnessError("Use revise for an already sealed activity")
        text = read_text(root / "requirements.md")
        if not text.strip():
            raise HarnessError("Empty requirements")
        self._seal(root, s, text, "Manual handover")
        s["status"] = "awaiting"
        s["message"] = "Requirements sealed"
        self.save(root, s)

    def context(self, project):
        base = self.project_dir(project) / "context"
        if base.is_symlink():
            raise HarnessError("Linked context directories are not supported")
        result = {}
        for p in sorted(base.glob("*.md")):
            path = safe_path(base, p.name)
            result[p.name] = read_text(path, 256_000)
        if sum(len(x.encode()) for x in result.values()) > 1_000_000:
            raise HarnessError("Project context too large; provide relevant extracts only")
        return result

    def _inputs(self, root, s):
        text = read_text(root / "requirements.md")
        if sha(text.encode()) != s["requirements_hash"]:
            raise HarnessError("Requirements changed outside revision workflow; use revise")
        inputs = {}
        for name, rec in s["artifacts"].items():
            p = safe_path(root, rec["path"])
            content = read_text(p)
            if sha(content.encode()) != rec["sha256"]:
                raise HarnessError(f"Recorded report changed: {name}")
            inputs[name] = content
        return text, inputs

    def _document_context(self, root, state, profile):
        project_docs, project_visuals = document_inputs(self.project_dir(profile['id']), profile.get('documents', []), 'project')
        activity_docs, activity_visuals = document_inputs(root, [item for item in state.get('documents', [])
                                                                  if item['revision'] == state['revision']], 'activity')
        direction, images = [], []
        for entry in state.get('direction', []):
            if entry['kind'] == 'future':
                continue
            item = dict(entry)
            supplied = item.pop('documents', [])
            if supplied:
                item['documents'], artwork = document_inputs(root, supplied, 'activity')
                activity_visuals.extend(artwork)
            if item.get('file'):
                data = safe_path(root, item['file']).read_bytes()
                if sha(data) != item['sha256']:
                    raise HarnessError('Supporting document changed after submission')
                if item.get('media_type'):
                    images.append({'name': Path(item['file']).name, 'path': item['file'], 'sha256': item['sha256']})
                else:
                    item['document_text'] = data.decode('utf-8')
            direction.append(item)
        # Bound actual invocation inputs, retaining the originals and explicitly
        # disclosing omissions when project and activity inputs combine.
        docs = project_docs + activity_docs
        visual_names = set()
        visuals = []
        size = 0
        for image in project_visuals + activity_visuals:
            if len(visuals) + len(images) < 60 and size + image['size'] <= 40_000_000:
                visuals.append(image)
                visual_names.add(image['name'])
                size += image['size']
        remaining = 600_000
        for doc in docs + [doc for item in direction for doc in item.get('documents', [])]:
            omitted = [asset['label'] for asset in doc['visuals'] if asset['name'] not in visual_names]
            if omitted:
                doc['notices'] = [*doc['notices'], 'Invocation visual limit omitted ' + ', '.join(omitted) + '. Consult the original.']
            text = doc['text'].encode()
            if len(text) > remaining:
                doc['text'] = text[:remaining].decode(errors='ignore')
                doc['notices'] = [*doc['notices'], 'Invocation text limit shortened this extract. Consult the original.']
            remaining = max(0, remaining - len(text))
        return docs, visuals + images, direction, images

    def _related_context(self, state):
        activity = state.get('related_activity')
        if not activity:
            return None
        result = {'activity': activity}
        report = state.get('related_report')
        if report:
            root = self.activity_dir(state['project'], 'engineering', activity)
            text = read_text(safe_path(root, report['path']))
            if sha(text.encode()) != report['sha256']:
                raise HarnessError('The linked activity report changed after commissioning')
            result.update(report=report['path'], sha256=report['sha256'], excerpt=text[:24000],
                          shortened=len(text) > 24000)
        return result

    def _question_context(self, root, state, question):
        text = question.get('text', '').strip()
        anchor = question.get('anchor', '').strip()
        if not text or len(text) > 12000 or len(anchor) > 500:
            raise HarnessError('Enter a question of up to 12,000 characters and a short reference')
        result = {'text': text, 'anchor': anchor}
        document = question.get('document')
        if document:
            if not document.startswith(('requirements-history/', 'reports/')) or not document.endswith('.md'):
                raise HarnessError('Select a recorded requirements or report revision')
            content = read_text(safe_path(root, document))
            if sha(content.encode()) != question.get('revision'):
                raise HarnessError('Question document revision changed')
            result.update(document=document, revision=question['revision'], document_text=content)
        result['earlier_exchanges'] = []
        exchanges = state.get('clarifications', [])[-4:]
        if question.get('followup'):
            focused = next((e for e in state.get('clarifications',[]) if e['run']==question['followup']),None)
            if not focused:
                raise HarnessError('Unknown follow-up exchange')
            result['followup'] = focused['run']
            exchanges = [focused, *[e for e in exchanges if e['run']!=focused['run']]]
        for exchange in exchanges:
            content = read_text(safe_path(root, exchange['answer']))
            if sha(content.encode()) != exchange['sha256']:
                raise HarnessError('Recorded clarification changed')
            result['earlier_exchanges'].append({'run':exchange['run'], 'question': exchange['text'], 'answer': content[:12000]})
        return result

    def project_documents(self, project):
        """Explicit choices from this project, never execution or review evidence."""
        choices = []
        # A document picker is read-only, including when another activity has an
        # interrupted run. Read retained state without invoking recovery.
        states = []
        base = self.project_dir(project)
        for kind, group in GROUPS.items():
            folder = base / group
            if folder.exists():
                for path in sorted(folder.iterdir()):
                    if path.is_dir() and (path / 'state.json').is_file():
                        record = read_json(safe_path(base, f'{group}/{identifier(path.name)}/state.json'))
                        if (record.get('project'), record.get('kind'), record.get('id'), record.get('version')) != (project, kind, path.name, 1):
                            raise HarnessError('Invalid activity record')
                        states.append(record)
        for state in states:
            records = {'requirements.md': {'path': f"requirements-history/r{state['revision']:03d}.md",
                                          'sha256': state['requirements_hash']}} if state['requirements_hash'] else {}
            names = ({'implementation-report.md', 'corrections-report.md', 'assessment.md', 'implementation-plan.md'}
                     if state['kind'] == 'engineering' else {'tutorial.md', 'example.md', 'guide.md'}
                     if state['status'] == 'closed' else set())
            records.update({name: rec for name, rec in state['artifacts'].items() if name in names})
            for name, rec in records.items():
                choices.append({'id': digest([state['kind'], state['id'], rec['path'], rec['sha256']]),
                    'activity': state['id'], 'kind': state['kind'], 'name': name,
                    'path': rec['path'], 'sha256': rec['sha256'], 'status': state['status']})
        return choices

    def select_project_documents(self, project, kind, activity, selected, expected_version):
        root, state = self._command_state(project, kind, activity)
        if state['status'] != 'awaiting' or state['approval_version'] != expected_version:
            raise HarnessError('Context selection requires the current awaiting request')
        choices = {d['id']: d for d in self.project_documents(project) if (d['kind'], d['activity']) != (kind, activity)}
        if len(selected) > 16 or len(set(selected)) != len(selected) or set(selected) - choices.keys():
            raise HarnessError('Select up to sixteen project document revisions')
        state['project_documents'] = [choices[value] for value in selected]
        self.event(state, 'project-context-selected', documents=state['project_documents'])
        self.save(root, state)

    def _project_document_inputs(self, state):
        result = []
        for rec in state.get('project_documents', []):
            root = self.activity_dir(state['project'], rec['kind'], rec['activity'])
            text = read_text(safe_path(root, rec['path']))
            if sha(text.encode()) != rec['sha256']:
                raise HarnessError('Selected project document changed')
            result.append({**rec, 'text': text, 'notices': [], 'visuals': [], 'placement': 'selected project context'})
        if sum(len(d['text'].encode()) for d in result) > 600_000:
            raise HarnessError('Selected context too large; select relevant documents only')
        return result

    def respond_to_clarification(self, project, kind, activity, text, expected_version, *, documents=()):
        root, state = self._command_state(project, kind, activity)
        origin = self.clarification(state)
        if (state['status'] != 'blocked' or not origin or state['approval_version'] != expected_version
                or state.get('reconciliation_required') or state.get('git_operation_pending') or not text.strip()
                or len(text) > 16000):
            raise HarnessError('Respond to the current clarification after completing any recovery')
        if origin['kind'] == 'human-action':
            raise HarnessError('Complete the human-action prerequisites and use explicit clarification resolution')
        self._resolve_clarification(state, origin, text, retain_documents(root, prepare_documents(documents)))
        self.save(root, state)

    @staticmethod
    def editable_document(state, name):
        if (state['status'] not in {'awaiting', 'human-action', 'ready-to-close', 'closed'}
                or any(state.get(key) for key in ('reconciliation_required', 'git_operation_pending', 'document_delivery_pending'))
                or name not in state['artifacts']):
            return False
        if state['kind'] == 'engineering':
            return (name == 'implementation-plan.md' and state['status'] == 'awaiting'
                    and state['stage'] in {'plan-review', 'implementation'}
                    and not any(d.get('action') == 'approve-run' and d.get('stage') == 'implementation' for d in state['decisions'])
                    and not any(r['stage'] == 'implementation' for r in state['runs']))
        return state['kind'] in {'documentation', 'operational-guidance'} and name in {'tutorial.md', 'example.md', 'guide.md'}

    @staticmethod
    def plan_contract(state):
        return {key: copy.deepcopy(state.get(key, [])) for key in
                ('scope', 'scope_roots', 'adopted_paths', 'proposed_test_commands')}

    def edit_document(self, project, kind, activity, name, text, expected_sha, *, preserve_contract=False):
        root, state = self._command_state(project, kind, activity)
        if (not self.editable_document(state, name) or state['artifacts'][name]['sha256'] != expected_sha
                or not text.strip() or len(text.encode()) > 1_000_000):
            raise HarnessError('Edit a current documentation, guidance or eligible engineering plan revision before implementation authorisation')
        if kind == 'engineering' and not preserve_contract:
            raise HarnessError('Confirm the structured scope and validation contract is unchanged; material changes require Request revision / replan')
        self._inputs(root, state)
        parent = copy.deepcopy(state['artifacts'][name])
        content = PROVENANCE_MARKERS[2] + '\n\n' + document_body(text)
        path = f'reports/manager-{uid()}/{name}'
        write_text(root / path, content)
        state['artifacts'][name] = {'path': path, 'sha256': sha(content.encode()), 'run': None,
                                   'author': 'Manager', 'created': now(), 'parent': parent}
        state.pop('manager_review', None)
        state.pop('delivery_review', None)
        if state.get('delivery_commit'):
            state.setdefault('previous_document_commits', []).append(state.pop('delivery_commit'))
        if kind == 'engineering':
            state['artifacts'][name]['structured_contract'] = self.plan_contract(state)
            state['plan_reviewed'], state['plan_binding'] = False, None
            state.pop('plan_review_disposition', None)
            if state.get('reviewed_validation'):
                state.setdefault('previous_validation_assurance', []).append(state.pop('reviewed_validation'))
            if state.get('validation_selection'):
                state.setdefault('previous_validation_selections', []).append(state.pop('validation_selection'))
            state['process_hash'] = load_process(self.process_root, kind)['digest']
        state['stage'] = 'plan-review' if kind == 'engineering' else 'doc-review' if kind == 'documentation' else 'guide-review'
        state['status'] = 'awaiting'
        state['message'] = 'Manager-authored revision saved; review outstanding for this revision.'
        self.event(state, 'document-edited', document=path, parent=parent, author='Manager')
        self.save(root, state)

    def review_bypass_preview(self, project, kind, activity):
        root, state = self._command_state(project, kind, activity)
        required = {'doc-review': 'guide.md', 'guide-review': 'guide.md',
                    'independent-review': 'implementation-report.md', 'acceptance': 'implementation-report.md'}
        if (state['status'] != 'awaiting' or state['stage'] not in required
                or required[state['stage']] not in state['artifacts'] or unresolved(state)
                or correction_decisions_pending(state) or state.get('reconciliation_required') or state.get('git_operation_pending')):
            raise HarnessError('Manager review requires a deliverable and disposition of outstanding findings')
        self._inputs(root, state)
        profile = self.profile(project)
        observed = self.repo_state(profile, kind)
        native = direct_snapshot(codex_repository(profile)) if observed else None
        if (observed != state['expected_snapshot'] or state.get('expected_native_snapshot') and native != state['expected_native_snapshot']
                or load_process(self.process_root, kind)['digest'] != state['process_hash']):
            raise HarnessError('Review inputs or repository changed; reconcile first')
        proposal = {'activity': [project, kind, activity], 'approval_version': state['approval_version'],
                    'stage': state['stage'], 'artifacts': state['artifacts'], 'requirements': state['requirements_hash'],
                    'context': digest(self.context(project)), 'selected_context': self._project_document_inputs(state),
                    'repository': native, 'repo': profile['repo'] if observed else None, 'findings': state['findings'],
                    'effect': 'Accepted following Manager review; independent review skipped by Manager decision. Historical findings remain unchanged.'}
        return {**proposal, 'digest': digest(proposal)}

    def bypass_review(self, project, kind, activity, expected_digest, reason):
        preview = self.review_bypass_preview(project, kind, activity)
        if not reason.strip() or preview['digest'] != expected_digest:
            raise HarnessError('Current Manager review preview and rationale required')
        root, state = self._command_state(project, kind, activity)
        state['decisions'].append({'action': 'skip-review', 'at': now(), 'reason': reason, 'approval': preview})
        state['manager_review'] = {'stage': state['stage'], 'artifacts': copy.deepcopy(state['artifacts']),
                                   'requirements': state['requirements_hash'], 'reason': reason, 'at': now()}
        if state['stage'] == 'independent-review':
            state['stage'], state['status'] = 'acceptance', 'awaiting'
        else:
            state['status'] = 'human-action' if kind == 'operational-guidance' else 'ready-to-close'
        if kind == 'engineering' and preview['stage'] == 'acceptance':
            observed = preview['repository']
            baseline = state.get('native_baseline', observed)
            paths = [p for p in candidate_changes(baseline, observed, state.get('adopted_paths', []))
                     if p not in set(state['protected']) - set(state.get('adopted_paths', []))
                     and engineering_path(p) and in_scope(p, state['scope'], state.get('scope_roots', []))]
            state['delivery_review'] = {'run': None, 'paths': paths, 'snapshot': observed['digest'], 'context': preview['context']}
        state['message'] = 'Accepted following Manager review; independent review skipped by Manager decision.'
        self.event(state, 'review-skipped', stage=preview['stage'], reason=reason)
        self.save(root, state)

    def _request(self, root, s, backend, *, approved_policy=None, question=None, budget=None):
        if question is None and s["status"] != "awaiting":
            raise HarnessError(f"Cannot launch from {s['status']}: {s['message']}")
        if question is None and self.clarification(s):
            raise HarnessError('Explicitly resolve the outstanding clarification before specialist continuation')
        p = self.profile(s["project"])
        if s.get('git_operation_pending') and question is None:
            raise HarnessError('Inspect and confirm the pending Git operation before continuing')
        stage = 'clarification' if question is not None else s["stage"]
        native = isinstance(backend, CodexBackend)
        hygiene = s.get('purpose') == 'hygiene'
        if question is not None and (s['kind'] != 'engineering' or not s['requirements_hash'] or s['status'] == 'running'):
            raise HarnessError('Clarification requires sealed engineering requirements')
        if native:
            if s['kind'] != 'operational-guidance':
                codex_repository(p)
            if s.get("reconciliation_required"):
                raise HarnessError("Owner repository reconciliation required")
        proc = load_process(self.process_root, s["kind"])
        if proc["digest"] != s["process_hash"] and question is None:
            raise HarnessError("Process definitions changed; use replan to approve a new process baseline")
        role, authority, required_outputs, permitted = CONTRACTS[stage]
        stage_config = ({"outputs": required_outputs, "transitions": permitted} if question is not None
                        else proc["definition"]["stages"][stage])
        outputs, transitions = stage_config["outputs"], stage_config["transitions"]
        text, inputs = self._inputs(root, s)
        context = self.context(s["project"])
        snap = self.repo_state(p, s["kind"])
        if snap != s["expected_snapshot"] and question is None:
            if native:
                self._repository_drift(root, s, "Repository changed since the previous stage")
            raise HarnessError("Repository changed since the previous stage; replan after inspecting changes")
        if stage == "implementation" and not plan_accepted(s):
            raise HarnessError("Implementation requires a reviewed plan or explicit Manager review bypass")
        if stage == "implementation" and s["plan_binding"] != self._plan_binding(s, context):
            raise HarnessError("Plan review inputs changed; replan before implementation")
        if stage == "implementation" and any(f["stage"] == "plan-review" for f in unresolved(s)):
            raise HarnessError("Unresolved plan blockers")
        if hygiene and stage in {'correction', 'acceptance'}:
            if not s.get('hygiene_review') or s['hygiene_review']['context'] != digest(context):
                raise HarnessError('Reassess the project before progressing with changed hygiene review inputs')
        if stage in {"correction", "doc-revision"}:
            selected = [f for f in s["findings"] if active_finding(f)]
            if not selected:
                raise HarnessError("Select individual actionable findings before corrections")
        else:
            selected = []
        allowed = s["scope"] if stage == "implementation" else sorted({path for f in selected for path in f["paths"]}) if stage == "correction" else []
        ordinary = stage == 'correction' and any(direct_correction(f) for f in selected)
        if ordinary:
            if not plan_accepted(s) or s['plan_binding'] != self._plan_binding(s, context):
                raise HarnessError('Corrective work requires a current reviewed engineering scope')
            allowed = sorted(set(allowed) | set(s['scope']))
        scope_roots = []
        if native and (stage == 'implementation' or ordinary):
            scope_roots = s.get('scope_roots', [])
        elif native and stage == 'correction':
            scope_roots = [root for root in s.get('scope_roots', []) if any(path.startswith(root + '/') for path in allowed)]
        if any(not in_scope(path, s['scope'], s.get('scope_roots', [])) for path in allowed):
            raise HarnessError("Correction requires scope expansion; replan first")
        protected = sorted(set(s["protected"]) - set(s.get('adopted_paths', []))) if native else s["protected"]
        if set(allowed) & set(protected):
            raise HarnessError("Approved write scope overlaps protected pre-existing work")
        if authority == "scoped-write" and not native and not p["fixture"]:
            raise HarnessError("Initial simulated write stages are restricted to disposable fixtures; no real source modifications")
        if authority == "scoped-write" and not native:
            fixture_required(Path(p["repo"]))
        if native and authority == "scoped-write" and (snap.get('git_initialised') is False
                or (not p['fixture'] and s.get('git_preparation', {}).get('branch') != snap['branch'])):
            raise HarnessError("Authorise local Git preparation before starting source changes")
        if native and authority == 'scoped-write':
            self.require_environment(s['project'])
        timeout = {'planning': 300, 'plan-review': 300, 'implementation': 600,
                    'independent-review': 300, 'correction': 600, 'acceptance': 300}.get(stage, 120)
        if budget is not None:
            if budget not in {120, 300, 600, 1200}:
                raise HarnessError("Select an available execution limit")
            timeout = budget
        documents, visuals, directions, images = self._document_context(root, s, p)
        documents.extend(self._project_document_inputs(s))
        request = {"activity": [s["project"], s["kind"], s["id"]], "stage": stage, "role": role,
                   "authority": authority, "outputs": outputs, "transitions": transitions, "objective": text,
                   "manager_guidance": question is None and "needs-clarification" in transitions,
                   'plan_review_disposition': s.get('plan_review_disposition',
                       'independently-reviewed' if s.get('plan_reviewed') else 'pending'),
                   "revision": s["revision"], "approval_version": s.get("approval_version", 0),
                   "process_hash": proc["digest"], "process": proc["texts"],
                   "specialist_instructions": (proc["texts"][f"agents/{role}.md"] if question is None
                                               else read_text(self.process_root / 'agents/operational-assistant.md')),
                   "context": context, "prior_reports": inputs, "repo": p["repo"] if snap else None,
                   "templates": stage_config.get("templates", []),
                   "snapshot": snap, "fixture": p["fixture"] and snap is not None, "scope": s["scope"],
                   "allowed_paths": allowed, "allowed_roots": scope_roots, "scope_roots": s.get('scope_roots', []),
                   "adopted_paths": s.get('adopted_paths', []), "protected": protected, "findings": s["findings"],
                   "direction": directions, "direction_images": images, "git_preparation": s.get('git_preparation'),
                   "input_documents": documents, "document_visuals": visuals,
                   "ordinary_correction": ordinary, "related_activity": self._related_context(s),
                   "owner_inputs": s.get("owner_inputs", []),
                   "selected": selected, "feedback": s["feedback"], "notes": s["notes"], "backend": backend.name,
                   "script_digest": digest(getattr(backend, "script", None)), "model": p.get("model"),
                   "reasoning": p.get("reasoning"), "test_commands": [],
                   "dependency_reads": [] if authority == "context-only" else p.get("dependency_reads", []),
                   "test_execution": "disabled in simulated provider", "timeout_seconds": timeout,
                   "restrictions": "No live agents, network, external command execution, Git mutations or deployments"}
        if authority != 'context-only':
            environment = self.project_environment(s['project'])
            request['development_environment'] = environment['configuration']
            request['environment_resources'] = environment['identities']
            from .compatibility import environment_status
            diagnostics = environment_status(self, s['project']) if p.get('environment_diagnostic') else None
            request['environment_diagnostic'] = {'status': diagnostics['status'] if diagnostics else 'verification-required',
                'reference': p.get('environment_diagnostic'), 'current': bool(diagnostics and diagnostics['current'])}
        instruction = getattr(backend, 'manager_instructions', '')
        if not isinstance(instruction, str) or len(instruction) > 16000:
            raise HarnessError('Invocation-specific Manager instructions must be at most 16,000 characters')
        request['manager_instructions'] = instruction
        if hygiene:
            request['purpose'] = 'hygiene'
        if question is not None:
            request['question'] = self._question_context(root, s, question)
            context = self.current_activity(s['project'], s['kind'], s['id'])
            # Observation time is the bound record time, not a changing wall clock.
            request['factory_context'] = context
            request['factory_help'] = OPERATIONAL_HELP
            guide = self.process_root/'docs/ui-onboarding.md'
            if guide.is_file():
                text = read_text(guide,100_000)
                heading = '## Manager workflow and operational assistance'
                if heading in text:
                    request['factory_help'] += '\n\nSource: docs/ui-onboarding.md, Manager workflow and operational assistance\n' + text.split(heading,1)[1][:12000]
            request['process_hash'] = digest({'current': proc['digest'], 'role': request['specialist_instructions']})
        validation = self.validation_options(s)
        request['validation_proposal'] = {'commands': s.get('proposed_test_commands', p.get('test_commands', [])),
                                          'plan': s['artifacts'].get('implementation-plan.md')}
        request['validation_provenance'] = validation
        if stage in {'implementation', 'independent-review', 'correction', 'acceptance'}:
            request['test_commands'] = validation['commands']
        if native:
            for dependency in request["dependency_reads"]:
                dep = Path(dependency).resolve(strict=True)
                if overlaps(dep, self.home) or overlaps(dep, self.process_root) or any(other["repo"] and overlaps(dep, Path(other["repo"])) for other in self.list_projects()):
                    raise HarnessError("Dependency read overlaps private factory or registered repository")
            observed = direct_snapshot(codex_repository(p)) if authority != "context-only" else {}
            if question is None and s.get("expected_native_snapshot") and observed != s["expected_native_snapshot"]:
                self._repository_drift(root, s, "Unexpected repository or Git metadata change")
            baseline = s.get("native_baseline") or observed
            original_files = (s['baseline'] or {}).get('files', baseline.get('files', {}))
            ignored_owner = set(baseline.get('files', {})) - set(original_files)
            request['owner_paths'] = sorted(set(s['protected']) | ignored_owner)
            protected = sorted(set(request['owner_paths']) - set(request['adopted_paths']))
            request['protected'] = protected
            request["working_directory"] = str(codex_repository(p)) if authority != "context-only" else "/"
            request["repository_before"] = observed
            request["activity_baseline"] = baseline
            request['engineering_autonomy'] = s['kind'] == 'engineering'
            request['allow_local_validation'] = authority != 'context-only' and question is None
            if validation['selection'] and not validation['commands'] and stage in {'implementation', 'independent-review', 'correction', 'acceptance'}:
                request['allow_local_validation'] = False
            request['delivery_paths'] = [path for path in (candidate_changes(baseline, observed, request['adopted_paths']) if observed else [])
                                         if path not in protected and engineering_path(path)
                                         and in_scope(path, s['scope'], s.get('scope_roots', []))]
            request['working_tree_changes'] = observed_changes(baseline, observed) if observed else []
            transport = root / "evidence" / "runs" / ("pending-" + str(s.get("approval_version", 0))) / "transport"
            if isinstance(backend, RestrictedCodexBackend) and (stage == 'acceptance' or stage == 'independent-review' and not hygiene):
                request['delivery_source'] = str(transport / 'scratch' / 'delivery-source')
            request["execution"] = backend.prepare(request, self.home, transport, approved_policy=approved_policy)
            request["test_execution"] = ("ordinary local verification within invocation authority; actual commands require report evidence"
                                         if request['allow_local_validation'] else "no local validation authorised")
            request["restrictions"] = "Native role permissions; no external operations, Git mutations, authentication changes or deployment. Preserve protected owner paths, including deletions. The file scope and protected paths are instructions checked against entry/exit snapshots, not OS-enforced per-file restrictions; transient modifications cannot be established from those snapshots."
            prompt = backend.bounded_prompt(request).encode()
            request["prompt_sha256"] = sha(prompt)
            request["prompt_bytes"] = len(prompt)
        if not native:
            from .configuration import settings, resolve
            if p.get("model") is not None or p.get("reasoning") is not None:
                raise HarnessError("Legacy project model settings require explicit reconciliation into factory/specialist settings")
            selection = resolve(settings(self.home), role, getattr(backend, "overrides", None))
            request.update(model=selection["model"], reasoning=selection["reasoning"], selection=selection)
        else:
            request["selection"] = request["execution"]["selection"]
        request["invocation_overrides"] = getattr(backend, "overrides", None) or {}
        request["repository_authority"] = ("repository-directory write (engineering scope is a separate approval contract)"
                                            if native and authority == "scoped-write" else
                                            "simulated fixture changes within approved paths" if authority == "scoped-write" else
                                            "repository read; Git metadata read-only" if authority == "read-only" else "context only; no repository grant")
        request['digest'] = digest(request)
        return request

    def preview(self, project, kind, activity, backend, *, question=None, budget=None):
        root, s = self._command_state(project, kind, activity)
        return self._request(root, s, backend, question=question, budget=budget)

    @staticmethod
    def validation_options(state):
        from .validation import options
        return options(state)

    def select_validation(self, project, kind, activity, commands, expected_digest, reason, *, legacy_reviewed=False, manager_amended=False):
        """Owner input only. The existing invocation approval remains mandatory."""
        from .validation import commands as validate_commands
        root, state = self._command_state(project, kind, activity)
        current = self.validation_options(state)
        if (kind != 'engineering' or state['status'] != 'awaiting'
                or state['stage'] not in {'implementation', 'independent-review', 'correction', 'acceptance'}
                or not plan_accepted(state)):
            raise HarnessError('Validation selection requires an awaiting engineering activity with an accepted plan')
        self._inputs(root, state)
        if current['digest'] != expected_digest:
            raise HarnessError('Validation selection became stale; review current commands and reports')
        if not reason.strip():
            raise HarnessError('Owner validation selection reason required')
        chosen = validate_commands(commands)
        reviewed = current['reviewed']
        if legacy_reviewed:
            if state.get('proposed_test_commands') is not None or reviewed or len(current['references']) != 2:
                raise HarnessError('Legacy declaration is only available for plans without structured validation; material changes require replan')
            source = 'Owner declaration of already reviewed legacy validation; owner must verify the cited plan and review'
        elif manager_amended:
            source = 'Manager-amended validation proposal; commands not independently reviewed'
        else:
            if set(chosen) - set((reviewed or current['selection'] or {}).get('commands', [])):
                raise HarnessError('Material validation changes require replan and independent review; commands were not reviewed')
            source = ('Owner selection from Manager-accepted validation; independent plan review skipped'
                      if state.get('plan_review_disposition') == 'skipped-by-manager'
                      else 'Owner selection from independently reviewed validation')
        record = {'commands': chosen, 'references': current['references'], 'reason': reason,
                  'provenance': source, 'at': now()}
        if legacy_reviewed:
            # Retain the full attested set so excluded commands can be reselected later.
            state['reviewed_validation'] = record
        state['validation_selection'] = record
        write_json(root / ('evidence/validation-selection-' + uid() + '.json'), record)
        self.event(state, 'validation-selected', **record)
        self.save(root, state)
        return record

    def execution_settings(self):
        from .configuration import settings, resolve, CATALOG, CATALOG_PROVENANCE
        value = settings(self.home)
        return {"settings": value, "catalog": CATALOG, "catalog_provenance": CATALOG_PROVENANCE,
                "effective": {role: resolve(value, role) for role in sorted({c[0] for c in CONTRACTS.values()})}}

    def invocation_artifact(self, project, kind, activity, run_id, name, *, limit=200_000):
        root,state = self.state(project,kind,activity)
        if name not in RUN_ARTIFACTS or run_id not in {r['id'] for r in state['runs']}:
            raise HarnessError('Unknown retained execution artifact')
        path = safe_path(root, f'evidence/runs/{identifier(run_id)}/{name}')
        with path.open('rb') as handle:
            data = handle.read(limit+1)
        return {'text':data[:limit].decode('utf-8',errors='replace'),'truncated':len(data)>limit}

    def invocation_history(self, project, kind, activity, *, include_evidence=True):
        """Stored, bounded evidence only. No target-file access or state mutation."""
        root = self.activity_dir(project, kind, activity)
        state = read_json(safe_path(root, "state.json"))
        records = []
        for summary in state["runs"]:
            run = root / "evidence" / "runs" / identifier(summary["id"])
            request = read_json(safe_path(run, "request.json")) if include_evidence else summary
            events = [e for e in state["events"] if e.get("run") == summary["id"]]
            outcome_path = run / 'outcome.json'
            outcome = read_json(safe_path(run, 'outcome.json')) if outcome_path.exists() else {}
            record = {**summary, "role": request.get('role', CONTRACTS[summary['stage']][0]), "provider": request.get("backend", summary["provider"]),
                      'lifecycle_status': ('interrupted' if summary['outcome'] == 'interrupted' else
                                           'failed' if summary['outcome'] == 'failed' else 'completed'),
                      'specialist_outcome': outcome.get('engineering', summary['outcome'] if summary['outcome'] not in {'failed', 'interrupted'} else None),
                      'transport_outcome': outcome.get('transport'),
                      'controller_outcome': outcome.get('controller'),
                      "requested_model": request.get("model"), "requested_reasoning": request.get("reasoning"),
                      "started": next((e["at"] for e in events if e["action"] == "run-started"), None),
                      "finished": next((e["at"] for e in reversed(events) if e["action"] in {"run-completed", "run-failed"}), None),
                      "approved_request": request if include_evidence else None, "evidence": {},
                      "diagnostics": [name for name in RESPONSE_DIAGNOSTIC_FILES if (run / 'transport' / name).is_file()]}
            # Fixed private artifact allowlist; never transport/raw output or arbitrary files.
            for name in RUN_ARTIFACTS:
                path = run / name
                if path.exists():
                    record['evidence'][name] = (self.invocation_artifact(project,kind,activity,summary['id'],name)
                                                if include_evidence else {'text':'Open this retained artifact to inspect it.','truncated':False})
            records.append(record)
        return records

    def save_execution_settings(self, factory, specialists, expected_revision):
        """Presentation callers hold the existing controller guard."""
        from .configuration import save_settings
        return save_settings(self.home, factory, specialists, expected_revision)

    def provider_readiness(self, project, kind=None, activity=None, *, question=False):
        """Local metadata only; never launches an executable or authenticated agent."""
        from .compatibility import status
        reasons = []
        prerequisite = "activity"
        try:
            profile = self.profile(project)
            repo = None if kind == 'operational-guidance' else codex_repository(profile)
            if kind not in WORKFLOWS or not activity:
                raise HarnessError(NATIVE_NOTICE)
            s = read_json(safe_path(self.activity_dir(project, kind, activity), 'state.json'))
            stage = 'clarification' if question else s['stage']
            require_native_workflow({'activity': [project, kind, activity], 'repo': str(repo) if repo else None,
                'stage': stage, 'role': CONTRACTS[stage][0], 'authority': CONTRACTS[stage][1],
                'purpose': s.get('purpose')}, self.home)
            if (not question and s['status'] != 'awaiting') or s.get('reconciliation_required'):
                raise HarnessError('Activity must be awaiting its next invocation with repository recovery complete')
            prerequisite = 'git'
            if CONTRACTS[stage][1] == 'scoped-write':
                profile = self.profile(project)
                branch = s.get('expected_snapshot', {}).get('branch')
                if branch is None or (not profile['fixture'] and s.get('git_preparation', {}).get('branch') != branch):
                    raise HarnessError('Select Review Git preparation and authorise local Git preparation before starting source changes')
                from .compatibility import require_target_write_accepted
                prerequisite = 'write'
                require_target_write_accepted(self.home, repo)
                prerequisite = 'environment'
                self.require_environment(project)
        except (HarnessError, OSError, ValueError) as exc:
            reasons.append("Codex readiness: " + str(exc))
        compatibility = status(self.home)
        if compatibility['status'] != 'approved':
            reasons.append("Codex compatibility: " + compatibility['reason'])
        category = ('provider' if not compatibility.get('identity') else 'compatibility'
                    if compatibility['status'] != 'approved' else prerequisite if reasons else 'approval')
        label, next_action = {
            'provider': ('provider unavailable', 'Review the installed Codex in Settings.'),
            'compatibility': ('compatibility required', 'Review installed Codex compatibility in Settings.'),
            'git': ('Git preparation required', 'Select Review Git preparation.'),
            'write': ('project write compatibility required', 'Review project write compatibility in Settings for this project.'),
            'environment': ('environment verification required', 'Open Project environment, refresh approved resources and run current diagnostics.'),
            'activity': ('activity decision required', 'Review the current activity decision or recovery before commissioning work.'),
            'approval': ('ready for approval', 'Preview next action, then explicitly approve one specialist invocation.'),
        }[category]
        return {"readiness_category": category, "readiness_label": label, "next_action": next_action, "available": not reasons, "reasons": reasons or [NATIVE_NOTICE, 'Preview validates actual native policy and repository inputs. Explicit approval authorises one specialist invocation only.'],
                "compatibility": "Codex " + str((compatibility['identity'] or {}).get('version', 'unavailable')) + ": " + compatibility['status'] + ". " + compatibility['reason'],
                "codex_compatibility": compatibility,
                "account_availability": "unknown"}

    def require_environment(self, project, *, required=False):
        """Configured runtime-dependent writes need current startup evidence."""
        from .compatibility import environment_status
        profile = self.profile(project)
        value = profile.get('development_environment') or {}
        configured = bool(value.get('tools') or value.get('path') or value.get('variables') or profile.get('dependency_reads'))
        if not required and not configured:
            return None
        evidence = environment_status(self, project)
        if not evidence['current'] or evidence['status'] != 'passed' or not value.get('tools'):
            raise HarnessError('Current successful configured environment diagnostics required. Refresh resources and run diagnostics; tool startup does not establish application validation.')
        return evidence

    @staticmethod
    def clarification(state):
        request = state.get('clarification_request')
        if request:
            return {**request, 'kind': request.get('kind', 'answer'), 'subject': request.get('subject', 'general')}
        if state['status'] != 'blocked' or state.get('reconciliation_required'):
            return None
        # A later explanation must not hide an older unresolved narrative request.
        run = next((r for r in reversed(state['runs']) if r['stage'] != 'clarification'), None)
        if run and run['outcome'] == 'needs-clarification' and not any(
                d.get('run') == run['id'] and d.get('kind') == 'clarification-response' for d in state.get('direction', [])):
            return {'run':run['id'], 'stage':run['stage'], 'summary':state['message'],
                    'kind':'answer', 'subject':'general', 'legacy':True}
        return None

    def human_action_status(self, project, state):
        from .compatibility import environment_status, require_target_write_accepted
        request = self.clarification(state)
        if not request or request['kind'] != 'human-action':
            return {'steps':[], 'ready':False, 'provisioned':False}
        supplied = next((v for v in reversed(state.get('owner_inputs', [])) if v.get('request_run') == request['run']), None)
        steps = []
        evidence_refs = {}
        if request['subject'] in {'environment','dependencies'}:
            try:
                evidence = environment_status(self, project)
                refreshed = evidence['environment']['configuration']['revision'] > request.get('environment_revision', -1)
                passed = evidence['current'] and evidence['status'] == 'passed' and bool(evidence['environment']['configuration']['tools'])
                evidence_refs['environment'] = self.profile(project).get('environment_diagnostic')
                evidence_refs['resources'] = evidence['environment']
            except (HarnessError, OSError, ValueError):
                refreshed = passed = False
            steps += [{'action':'environment', 'label':'Refresh approved project resources', 'complete':refreshed},
                      {'action':'diagnostics', 'label':'Verify configured tool startup', 'complete':bool(refreshed and passed)}]
        if request['subject'] == 'dependencies' and state['kind'] == 'engineering':
            steps.append({'action':'provisioning', 'label':'Review and accept human provisioning', 'complete':bool(supplied)})
        if state['kind'] == 'engineering' and CONTRACTS[request['stage']][1] == 'scoped-write':
            try:
                evidence_refs['write_acceptance'] = require_target_write_accepted(self.home, self.profile(project)['repo'])
                accepted = True
            except (HarnessError, OSError, ValueError):
                accepted = False
            steps.append({'action':'write-access', 'label':'Verify and accept current project write access', 'complete':accepted})
        return {'steps':steps, 'ready':all(s['complete'] for s in steps), 'provisioned':bool(supplied), 'evidence':evidence_refs}

    def current_activity(self, project, kind, activity, *, _retry=True):
        """Bounded read-only Manager context; reports remain separate immutable evidence."""
        from .compatibility import environment_status, status, target_write_layout
        root, state = self.state(project, kind, activity)
        profile = self.profile(project)
        request = self.clarification(state)
        readiness = self.provider_readiness(project, kind, activity)
        progress = self.progress(project, kind, activity)
        environment = {'status':'not-configured', 'current':False, 'checks':[]}
        layout_changes = []
        if profile['repo'] and state['status'] != 'running' and not state.get('reconciliation_required'):
            try:
                value = environment_status(self, project)
                configuration = value['environment']['configuration']
                configured = bool(configuration['tools'] or configuration['path'] or configuration['variables'] or profile.get('dependency_reads'))
                environment = {'status':value['status'] if configured else 'not-configured', 'current':value['current'],
                    'revision':value['environment']['configuration']['revision'],
                    'assessment':profile.get('environment_diagnostic'),
                    'checks':[{k:c.get(k) for k in ('name','host_available','result','output')} for c in (value['assessment'] or {}).get('checks', [])]}
                previous = status(self.home, profile['repo']).get('assessment') or {}
                before = next((c.get('target_layout', {}).get('paths', {}) for c in previous.get('checks', []) if c.get('target_layout')), {})
                after = target_write_layout(profile['repo'])['paths']
                layout_changes = [f'{p}: {v} → {after.get(p)}' for p,v in before.items() if after.get(p) != v]
            except (HarnessError, OSError, ValueError) as exc:
                environment.update(status='verification-required', reason=str(exc))
        human = self.human_action_status(project, state) if state['status'] != 'running' else {'steps':[], 'ready':False, 'provisioned':False}
        actions = ['requirements', 'project-settings', 'factory-settings']
        if profile['repo'] and state['status'] != 'running' and not state.get('reconciliation_required'):
            actions += ['environment','diagnostics','write-access']
        if request:
            if request['kind'] == 'human-action':
                if any(step['action']=='provisioning' and not step['complete'] for step in human['steps']):
                    actions += ['provisioning']
                if human['ready']:
                    actions += ['resolve']
            else:
                actions += ['respond']
        elif state['status'] == 'awaiting':
            actions += ['preview']
        if state['status'] == 'running' and progress.get('status') == 'interrupted':
            actions += ['recover']
        if request:
            next_action = next((s['action'] for s in human['steps'] if not s['complete']), 'resolve') if request['kind'] == 'human-action' else 'respond'
        elif state['status'] == 'running':
            next_action = 'recover' if 'recover' in actions else None
        elif state.get('reconciliation_required'):
            next_action = None
        elif state['status'] == 'awaiting':
            next_action = {'environment':'environment','write':'write-access','provider':'factory-settings','compatibility':'factory-settings'}.get(readiness['readiness_category'], 'preview')
        else:
            next_action = None
        direction = state.get('direction', [])
        resolved = next((d for d in reversed(direction) if d.get('kind') == 'clarification-response'), None)
        result = {'activity':[project,kind,activity], 'recorded_at':state['updated'], 'version':state.get('approval_version', 0),
            'objective':read_text(root/'requirements.md')[:600], 'stage':state['stage'], 'status':state['status'],
            'message':state['message'], 'request':request, 'human_action':human, 'environment':environment,
            'readiness':{k:readiness[k] for k in ('available','readiness_category','next_action','reasons')},
            'execution':{k:progress.get(k) for k in ('run','status','stage','specialist_outcome','observation')},
            'layout_changes':layout_changes, 'resolution':resolved,
            'actions':{a:{'label':ACTION_GUIDANCE[a][0], 'why':ACTION_GUIDANCE[a][1], 'effect':ACTION_GUIDANCE[a][2]} for a in actions},
            'next_action':next_action,
            'completed':[{'run':r['id'],'stage':r['stage'],'outcome':r['outcome']} for r in state['runs'][-8:]],
            'recent_decisions':[{k:d[k] for k in ('at','action','reason','run') if k in d} for d in state['decisions'][-5:]],
            'assistance_available':kind == 'engineering' and bool(state['requirements_hash']) and state['status'] != 'running' and not state.get('reconciliation_required')}
        result['actions']['requirements']['report'] = digest(f"requirements-history/r{state['revision']:03d}.md")
        result['milestones'] = (['Requirements sealed'] if state.get('requirements_hash') else []) + (
            ['Implementation plan independently reviewed'] if state.get('plan_reviewed') else []) + (
            ['Human provisioning accepted'] if state.get('owner_inputs') else [])
        result['requirements_reference'] = {'path':f"requirements-history/r{state['revision']:03d}.md",'sha256':state['requirements_hash']}
        result['report_references'] = state['artifacts']
        if self.state(project, kind, activity)[1].get('approval_version', 0) != state.get('approval_version', 0):
            if _retry:
                return self.current_activity(project,kind,activity,_retry=False)
            raise HarnessError('Activity changed while reading; refresh current position')
        return result

    def recovery_readiness(self, project, kind, activity):
        """Private evidence projection only; never observes source or mutates state."""
        root = self.activity_dir(project, kind, activity)
        state = read_json(safe_path(root, "state.json"))
        if not state.get("reconciliation_required"):
            return None
        try:
            execution = self._reconciliation_execution(root, state)
        except HarnessError as exc:
            return {"preview_available": False, "stop_required": False, "reason": str(exc)}
        confirmation = state.get("process_stop_confirmation")
        confirmed = bool(confirmation and confirmation["run"] == state.get("active_run")
                         and confirmation["execution_digest"] == digest(execution))
        available = bool(execution.get("cleanup_complete") or confirmed)
        return {"preview_available": available, "stop_required": not available,
                "run": state.get("active_run"), "execution_digest": digest(execution),
                "reason": "Termination established or separately confirmed. Review same-stage recovery for an unchanged unsuccessful invocation, or reconcile repository changes before fresh planning." if available else
                          "Process termination is unknown. Source inspection is not yet permitted; verify all invocation processes stopped, then record your explicit statement and reason."}

    def repository_guard(self, repo):
        # Cross-workspace serialization in addition to the local controller lock.
        shared = private_root(Path(tempfile.gettempdir()) / f"n3-harness-locks-{os.getuid()}")
        return lock(shared / (digest(repo) + ".lock"))

    def next(self, project, kind, activity, backend, confirm, *, question=None, budget=None):
        profile = self.profile(project)
        if profile["repo"] and kind != "operational-guidance":
            with self.repository_guard(profile['repo']):
                return self._next(project, kind, activity, backend, confirm, question=question, budget=budget)
        return self._next(project, kind, activity, backend, confirm, question=question, budget=budget)

    def _next(self, project, kind, activity, backend, confirm, *, question=None, budget=None):
        root, s = self._command_state(project, kind, activity)
        req = self._request(root, s, backend, question=question, budget=budget)
        if not confirm(req):
            return False
        # Re-read all meaningful inputs after the owner has seen them.
        root, s = self._command_state(project, kind, activity)
        current = self._request(root, s, backend, approved_policy=(req.get('execution') or {}).get('policy'),
                                question=question, budget=budget)
        if current["digest"] != req["digest"]:
            raise HarnessError("Approval became stale; review the new request")
        native = isinstance(backend, CodexBackend)
        run_id = Path(current["execution"]["transport"]).parent.name if native else uid()
        run = root / "evidence" / "runs" / run_id
        run.mkdir(parents=True, mode=0o700, exist_ok=False)
        write_json(run / "request.json", current)
        if s.get('initial_draft'):
            s['initial_draft'] = False
            self.event(s, 'requirements-sealed', revision=s['revision'], sha256=s['requirements_hash'], run=run_id, request=req['digest'])
        if native and question is None:
            # Persist the actual first native entry state before running anything;
            # failures, interruption, reconciliation and replan never replace it.
            s.setdefault("native_baseline", current["activity_baseline"])
        original_status, original_message = s['status'], s['message']
        decision = {"at": now(), "action": "approve-run", "run": run_id, "request": req["digest"], "stage": current["stage"]}
        s["decisions"].append(decision)
        s["status"] = "running"
        s["message"] = "Running " + current["role"].replace("-", " ")
        s["native_run"] = native
        s["active_run"] = run_id
        s['controller_process'] = process_identity(os.getpid())
        s.pop('response_recovery_run', None)
        self.event(s, "run-started", run=run_id, stage=current["stage"], provider=backend.name)
        self.save(root, s)
        started = time.monotonic()
        observed_after = None
        failure_kind = "provider-or-transport"
        self._guard_owner.run = run_id
        try:
            result = backend.run(current)
            failure_kind = "invalid-response"
            result = validate_result(result, current)
            if not native:
                write_json(run / "result.json", result)
            if native:
                observed_after = self._observe_native(run, s, current, backend)
                if observed_after is None:
                    failure_kind = "repository-state-unknown"
                    raise HarnessError("Repository state unknown; explicit owner reconciliation required")
                evidence = read_json(run / "changes.json")
                if not evidence["git_unchanged"]:
                    failure_kind = "git-boundary-violation"
                    raise HarnessError("Git metadata or repository identity boundary violation")
                paths = {r["path"] for r in evidence["changes"]}
                if current["authority"] != "scoped-write" and paths:
                    failure_kind = "readonly-violation"
                    raise HarnessError("Read-only repository boundary violation")
                if current['ordinary_correction'] and result['outcome'] == 'needs-clarification' and paths:
                    failure_kind = 'scope-violation'
                    raise HarnessError('Correction changed source while requesting additional authority. Inspect the retained changes.')
                if any(not engineering_path(path) or path in current['protected']
                       or not in_scope(path, current['allowed_paths'], current['allowed_roots']) for path in paths):
                    failure_kind = "scope-violation"
                    raise HarnessError("Observed out-of-scope source changes; owner reconciliation required")
                if "changes" in result:
                    raise HarnessError("Native result cannot declare source patches")
            result = validate_result(result, current)
            failure_kind = "specialist-contract-violation"
            try:
                self._check_result(s, current, result)
            except HarnessError as exc:
                from .backends import ResponseContractError
                raise ResponseContractError(str(exc), '$/scope' if current['stage'] == 'planning' else None) from exc
            write_json(run / 'result.json', result)
            # Check process, project/context and report inputs again; no agent may redefine authority.
            failure_kind = "inputs-changed"
            p = self.profile(project)
            process_hash = load_process(self.process_root, kind)["digest"]
            if question is not None:
                process_hash = digest({'current': process_hash, 'role': read_text(self.process_root / 'agents/operational-assistant.md')})
            if (process_hash != current["process_hash"] or (p['repo'] != current['repo'] and kind != 'operational-guidance')
                    or self.context(project) != current["context"] or self._inputs(root, s) != (current['objective'], current['prior_reports'])
                    or self._document_context(root, s, p) != (current['input_documents'], current['document_visuals'],
                                                              current['direction'], current['direction_images'])
                    or self._related_context(s) != current['related_activity']
                    or (question is not None and self._question_context(root, s, question) != current['question'])):
                raise HarnessError("Inputs changed during execution")
            before = self.repo_state(p, kind)
            if not native and before != current["snapshot"]:
                raise HarnessError("Target changed during execution")
            changes = result.get("changes", {})
            if changes and not native:
                validate_changes(Path(p["repo"]), changes, set(current["allowed_paths"]), set(current["protected"]), before)
                write_json(run / "candidate.json", changes)
                parts = []
                for name, value in sorted(changes.items()):
                    path = safe_path(Path(p["repo"]), name, allow_missing=True)
                    old = read_text(path, 32_000_000) if path.exists() else ""
                    parts.extend(difflib.unified_diff(old.splitlines(keepends=True), (value or "").splitlines(keepends=True),
                                                      fromfile="before/" + name, tofile="after/" + name))
                write_text(run / "changes.diff", "".join(parts))
                apply_fixture_changes(Path(p["repo"]), changes, set(current["allowed_paths"]), set(current["protected"]), before,
                                      lambda j: write_json(run / "application.json", j))
            after = self.repo_state(p, kind)
            if not native and before and after:
                delta = {n for n in set(before["files"]) | set(after["files"]) if before["files"].get(n) != after["files"].get(n)}
                if delta - set(changes) or before["index"] != after["index"] or before["head"] != after["head"] or before["branch"] != after["branch"]:
                    raise HarnessError("Unexpected source or Git state change; inspect evidence")
            if not native:
                write_json(run / "repository-after.json", after)
            updated = copy.deepcopy(s)
            if native:
                if question is None:
                    updated["expected_native_snapshot"] = observed_after
                changes = {r["path"]: None for r in read_json(run / "changes.json")["changes"]}
            if question is None:
                self._complete(root, updated, current, result, run_id, after)
            else:
                updated['status'], updated['message'] = original_status, original_message
                answer = f'reports/{run_id}/explanation.md'
                content = result['artifacts']['explanation.md']
                if not native:
                    content = 'Simulated response for workflow verification.\n\n' + content
                write_text(root / answer, content)
                updated.setdefault('clarifications', []).append({
                    **{k: v for k, v in current['question'].items() if k not in {'document_text', 'earlier_exchanges'}},
                    'answer': answer, 'sha256': sha(content.encode()), 'run': run_id, 'at': now(), 'provider': backend.name})
                exchange = updated['clarifications'][-1]
                from .manager import action_reference
                exchange['action_references'] = [v for v in result.get('action_references',[]) if action_reference(v,current['factory_context']['actions'])]
                if result.get('environment_proposals'):
                    proposal = result['environment_proposals'][0]
                    try:
                        from .configuration import ENVIRONMENT_DEFAULT
                        variables = proposal['variables']
                        if not isinstance(variables,list) or any(not isinstance(v,dict) or set(v)!={'name','path'} for v in variables):
                            raise HarnessError('Variables must be unique named paths')
                        if len({v['name'] for v in variables}) != len(variables):
                            raise HarnessError('Duplicate resource variable')
                        revision = (p.get('development_environment') or {}).get('revision',0)
                        configuration = {**ENVIRONMENT_DEFAULT, **{k:proposal[k] for k in ('path','tools','provisioning_files','provisioning')},
                                         'variables':{v['name']:v['path'] for v in variables},'revision':revision+1}
                        checked = self.validate_project_environment(project,configuration,proposal['dependency_reads'])
                        exchange['environment_proposal'] = {'revision':revision,'reason':proposal['reason'],
                            'configuration':checked['configuration'],'dependency_reads':checked['dependency_reads']}
                    except (HarnessError,OSError,ValueError,TypeError,KeyError):
                        exchange['proposal_error'] = 'The resource proposal failed deterministic validation. Review approved Project environment controls; no access was granted.'
            updated["runs"].append({"id": run_id, "stage": current["stage"], "role": current["role"], "provider": backend.name,
                              "seconds": round(time.monotonic() - started, 3), "usage": result.get("usage"), "outcome": result["outcome"],
                              "changed_paths": sorted(changes), "local_agent_tests": "see validated report; not inferred from transport" if native else "not executed (simulation)",
                              "execution": getattr(backend, "execution", None) if native else None})
            write_json(run / "outcome.json", {"controller": "completed", "engineering": result["outcome"],
                                               "transport": (getattr(backend, "execution", None) or {}).get("outcome")})
            self.event(updated, "run-completed", run=run_id, stage=current["stage"], outcome=result["outcome"],
                       next_stage=updated["stage"], workflow_status=updated["status"])
            updated["active_run"] = None
            self.save(root, updated)
            if native:
                for name in ('final-response.bin', 'native-diagnostics.json'):
                    (run / 'transport' / name).unlink(missing_ok=True)
            return True
        except (Exception, KeyboardInterrupt) as exc:
            if native:
                metadata = getattr(backend, 'response_metadata', None)
                if (failure_kind == 'provider-or-transport' and
                        (metadata is not None or (getattr(backend, 'execution', None) or {}).get('response_failure'))):
                    failure_kind = 'invalid-response'
                transport = run / 'transport'
                if metadata is not None and not (transport / 'response-diagnostics.json').exists():
                    from .backends import retain_response_failure
                    retain_response_failure(transport, metadata, exc)
                if observed_after is None:
                    observed_after = self._observe_native(run, s, current, backend)
                execution = getattr(backend, "execution", None) or {}
                recoverable = recoverable_failure(failure_kind, execution)
                s["reconciliation_required"] = not (
                    (question is not None or (current['authority'] == 'context-only'
                     or recoverable) and execution.get('cleanup_complete')
                     or execution.get("process_started") is False)
                    and observed_after is not None and observed_after == current["repository_before"])
                if (not s['reconciliation_required'] and question is None
                        and recoverable):
                    s['response_recovery_run'] = run_id
                s.pop("process_stop_confirmation", None)
                if not s["reconciliation_required"] and not s.get('response_recovery_run'):
                    s["active_run"] = None
            # Any candidate application journal is kept. Never roll back unknown human work.
            detail = str(exc) or "Execution interrupted"
            s["status"], s["message"] = ((original_status, original_message)
                                        if question is not None and not s.get('reconciliation_required') else ('blocked', detail))
            s["runs"].append({"id": run_id, "stage": current["stage"], "provider": backend.name,
                              "seconds": round(time.monotonic() - started, 3), "usage": (getattr(backend, "execution", None) or {}).get("usage"), "outcome": "failed",
                              "execution": getattr(backend, "execution", None) if native else None})
            if native and (run / "changes.json").exists():
                s["runs"][-1]["changed_paths"] = [r["path"] for r in read_json(run / "changes.json")["changes"]]
            write_json(run / "outcome.json", {"controller": failure_kind, "engineering": None,
                                               "transport": (getattr(backend, "execution", None) or {}).get("outcome")})
            if question is not None and not s.get('reconciliation_required'):
                s['active_run'] = None
            self.event(s, "run-failed", run=run_id, error=detail)
            write_text(run / "failure.txt", detail)
            self.save(root, s)
            raise HarnessError(detail) from exc
        finally:
            self._guard_owner.run = None

    def _observe_native(self, run, state, request, backend=None):
        """Called only after supervisor exit; on interruption an absent identity is unknown."""
        execution = getattr(backend, "execution", None) if backend else None
        transport = run / "transport"
        if execution is None and (run / "execution.json").exists():
            execution = read_json(run / "execution.json")
        if execution is None and (transport / "transport.json").exists():
            execution = read_json(transport / "transport.json")
        if backend is not None and execution is not None:
            backend.execution = execution
        # The disabled public provider never spawned. All other missing supervisor
        # evidence is conservatively unknown, never a source-unchanged assertion.
        if execution is None:
            execution = {"outcome": "disabled" if backend is not None and type(backend) is CodexBackend else "interrupted",
                         "cleanup_complete": backend is not None and type(backend) is CodexBackend, "usage": None}
        write_json(run / "execution.json", execution)
        if not execution.get("cleanup_complete"):
            write_json(run / "repository-after.json", {"state": "unknown", "reason": "Process termination not established"})
            return None
        try:
            if request['authority'] == 'context-only':
                write_json(run / 'repository-after.json', {})
                write_json(run / 'changes.json', {'git_unchanged': True, 'changes': [], 'cumulative': []})
                return {}
            profile = self.profile(state["project"])
            root = codex_repository(profile)
            after = direct_snapshot(root)
            write_json(run / "repository-after.json", after)
            evidence = direct_evidence(root, request["repository_before"], after, request["activity_baseline"])
            evidence["owner_inputs"] = request.get("owner_inputs", [])
            write_json(run / "changes.json", evidence)
            write_text(run / "cumulative.diff", direct_diff(root))
            return after
        except (HarnessError, OSError) as exc:
            write_json(run / "repository-after.json", {"state": "unknown", "reason": str(exc)})
            return None
        finally:
            # Raw final-file cleanup must not remove private diagnostic copies.
            final = transport / 'final.json'
            if final.is_file() or final.is_symlink():
                final.unlink(missing_ok=True)

    def progress(self, project, kind, activity):
        """Read-only projection; must not take the workflow lock or call state()."""
        root = self.activity_dir(project, kind, activity)
        state = read_json(root / "state.json")
        run_id = state.get("active_run") or (state["runs"][-1]["id"] if state["runs"] else None)
        if not run_id:
            return {"status": None, "workflow_status": state['status'], "activity_stage": state['stage'], "execution": None}
        run = root / "evidence" / "runs" / identifier(run_id)
        request = read_json(run / "request.json")
        path = run / "transport" / "progress.json"
        execution = read_json(path) if path.exists() else None
        terminal = run / "execution.json"
        if state["status"] != "running" and terminal.exists():
            execution = read_json(terminal)
        summary = next((r for r in state["runs"] if r["id"] == run_id), None)
        if execution is None and summary:
            execution = {"outcome": summary["outcome"], "seconds": summary.get("seconds"),
                         "usage": summary.get("usage"), "reported_model": None, "reported_reasoning": None}
        started = next((e["at"] for e in state["events"] if e.get("run") == run_id and e["action"] == "run-started"), None)
        finished = next((e["at"] for e in reversed(state["events"]) if e.get("run") == run_id and e["action"] in {"run-completed", "run-failed"}), None)
        elapsed = (execution or {}).get("seconds")
        if state["status"] == "running" and started:
            from datetime import datetime
            elapsed = round(max(0, (datetime.fromisoformat(now()) - datetime.fromisoformat(started)).total_seconds()), 3)
        outcome_path = run / 'outcome.json'
        outcome = read_json(outcome_path) if outcome_path.exists() else {}
        lifecycle = (('running' if execution and execution.get('outcome') not in {'starting', None} else 'starting') if state['status'] == 'running' and state.get('active_run') == run_id else
                     'completed' if outcome.get('controller') == 'completed' else
                     'cancelled' if (execution or {}).get('outcome') == 'cancelled' else
                     'interrupted' if summary and summary['outcome'] == 'interrupted' else
                     'failed' if summary and summary['outcome'] == 'failed' else
                     'completed' if summary else 'interrupted')
        observation = ''
        if state['status'] == 'running':
            process = run / 'transport/process.json'
            alive = same_process(read_json(process)) if process.exists() else None
            locked = lock_busy(self.home / 'locks/controller.lock')
            controller = state.get('controller_process')
            owned = (locked and (not controller or same_process(controller))) or getattr(self._guard_owner,'run',None) == run_id
            if alive:
                lifecycle = 'running'
                observation = 'Supervisor identity is active.' if owned else 'Supervisor is active; controller ownership is unavailable. Cancellation does not establish termination.'
            elif owned:
                lifecycle = 'finalising' if execution and execution.get('outcome') not in {None, 'starting', 'running'} else 'starting'
                observation = 'Authorised controller is preparing or verifying this invocation. Recovery is not required.'
            else:
                lifecycle = 'interrupted'
                observation = 'Controller ownership is unavailable. Explicit interruption verification is required; process termination is not established by missing progress.'
        return {"status": lifecycle, "workflow_status": state['status'], "activity_stage": state['stage'],
                "observed_at": now(), "observation": observation,
                "specialist_outcome": outcome.get('engineering', summary.get('outcome') if summary and summary['outcome'] not in {'failed', 'interrupted'} else None),
                "transport_outcome": outcome.get('transport', (execution or {}).get('outcome')),
                "run": run_id, "stage": request["stage"], "role": request["role"],
                "provider": request["backend"], "requested_model": request["model"], "requested_reasoning": request["reasoning"],
                "started": started, "finished": finished, "elapsed_seconds": elapsed,
                "cancellation_requested": state["status"] == "running" and (run / "transport/cancel-request.json").exists(),
                "cancellation_supported": state["status"] == "running" and bool(state.get("native_run")),
                "message": state["message"], "reconciliation_required": bool(state.get("reconciliation_required")),
                "failure_reason": next((e.get("error") for e in reversed(state["events"]) if e.get("run") == run_id and e["action"] == "run-failed"), None),
                "changed_paths": summary.get("changed_paths") if summary else None,
                "execution": execution}

    def cancel(self, project, kind, activity, expected_run=None):
        """Cancellation is independent of the controller lock held during execution."""
        root = self.activity_dir(project, kind, activity)
        state = read_json(root / "state.json")
        if state["status"] != "running" or not state.get("native_run"):
            raise HarnessError("No native invocation to cancel")
        if expected_run is not None and state.get("active_run") != expected_run:
            raise HarnessError("Active invocation changed; cancellation rejected")
        path = root / "evidence" / "runs" / identifier(state["active_run"]) / "transport" / "process.json"
        if not path.exists() or not (path.parent / "progress.json").exists():
            raise HarnessError("Supervisor not yet ready; retry cancellation")
        requested = terminate_supervisor(read_json(path))
        if requested:
            write_json(path.parent / 'cancel-request.json', {'run': state['active_run'], 'at': now()})
        return requested

    def _repository_drift(self, root, state, reason):
        """Reject drift and invalidate approval without adopting its source state."""
        state["reconciliation_required"] = True
        state["reconciliation_cause"] = {"kind": "between-invocations", "reason": reason}
        state.pop("process_stop_confirmation", None)
        state["active_run"] = None
        state["status"] = "blocked"
        state["message"] = reason + "; owner reconciliation required"
        state["plan_reviewed"] = False
        state.pop('plan_review_disposition', None)
        state["plan_binding"] = None
        self.event(state, "repository-drift", reason=reason)
        self.save(root, state)
        raise HarnessError(state["message"])

    def _reconciliation_execution(self, root, state):
        """Read private process evidence only; never inspect repository source."""
        if not state.get("reconciliation_required"):
            raise HarnessError("No repository reconciliation pending")
        if state.get("active_run") is None:
            if state.get("reconciliation_cause", {}).get("kind") != "between-invocations":
                raise HarnessError("Missing recovery execution evidence")
            return {"outcome": "prelaunch-drift", "cleanup_complete": True}
        run = root / "evidence" / "runs" / identifier(state["active_run"])
        process_file = run / "transport" / "process.json"
        if process_file.exists() and same_process(read_json(process_file)):
            raise HarnessError("Supervisor remains active; stop it before repository reconciliation")
        return read_json(run / "execution.json")

    def confirm_processes_stopped(self, project, kind, activity, reason, *, expected_run=None, expected_execution_digest=None):
        """Explicit owner statement for unknown cleanup, before any source preview.

        Caller holds the controller guard. This neither kills a stale PID nor
        claims the controller independently verified the owner's statement.
        """
        if not reason.strip():
            raise HarnessError("Owner process-stop confirmation reason required")
        root, state = self._command_state(project, kind, activity)
        execution = self._reconciliation_execution(root, state)
        if ((expected_run is not None and expected_run != state.get("active_run"))
                or (expected_execution_digest is not None and expected_execution_digest != digest(execution))):
            raise HarnessError("Process-stop statement became stale; inspect current execution evidence")
        if execution.get("cleanup_complete"):
            raise HarnessError("Process cleanup already established; reconciliation preview is available")
        confirmation = {"run": state["active_run"], "execution_digest": digest(execution),
                        "at": now(), "reason": reason}
        write_json(root / "evidence" / ("process-stop-confirmation-" + uid() + ".json"), confirmation)
        state["process_stop_confirmation"] = confirmation
        self.event(state, "owner-confirmed-processes-stopped", **confirmation)
        self.save(root, state)
        return confirmation

    def reconciliation_preview(self, project, kind, activity):
        root, state = self._command_state(project, kind, activity)
        execution = self._reconciliation_execution(root, state)
        confirmation = state.get("process_stop_confirmation")
        if not execution.get("cleanup_complete") and not (
                confirmation and confirmation["run"] == state["active_run"]
                and confirmation["execution_digest"] == digest(execution)):
            raise HarnessError("Owner must explicitly verify invocation processes stopped using confirm_processes_stopped before repository inspection")
        repo = None if kind == "operational-guidance" else codex_repository(self.profile(project))
        observed = direct_snapshot(repo) if repo else {}
        reference = state.get("expected_native_snapshot") or state["expected_snapshot"]
        owner_input_changes = None
        if state.get("active_run"):
            after_path = root / "evidence" / "runs" / state["active_run"] / "repository-after.json"
            after = read_json(after_path) if after_path.exists() else {}
            if execution.get("cleanup_complete") and "files" in after:
                reference = after
                owner_input_changes = observed_changes(reference, observed)
        elif reference:
            owner_input_changes = observed_changes(reference, observed)
        preview = {"owner_process_confirmation_required": False, "process_stop_confirmation": confirmation,
                   "run": state.get('active_run'),
                   "activity": [project, kind, activity], "approval_version": state["approval_version"],
                   "execution": execution, "cause": state.get("reconciliation_cause"),
                   "repository": observed, "owner_input_changes": owner_input_changes,
                   "cumulative_changes": observed_changes(state["native_baseline"], observed) if state.get("native_baseline") else [],
                   "attribution": "No repository changes observed since the last stopped observation" if owner_input_changes == [] else "owner changes since last stopped observation" if owner_input_changes is not None else "unknown; repository state confirmation does not establish authorship"}
        preview["digest"] = digest(preview)
        return preview

    def response_recovery_preview(self, project, kind, activity):
        """Re-establish a stopped, unchanged unsuccessful invocation; never replay it."""
        root, state = self._command_state(project, kind, activity)
        run_id = state.get('response_recovery_run') or state.get('active_run')
        if state['status'] != 'blocked' or not run_id:
            raise HarnessError('No unsuccessful invocation eligible for stage recovery')
        run = root / 'evidence/runs' / identifier(run_id)
        req = read_json(safe_path(run, 'request.json'))
        execution = read_json(safe_path(run, 'execution.json'))
        outcome = read_json(safe_path(run, 'outcome.json'))
        evidence = read_json(safe_path(run, 'changes.json'))
        after = read_json(safe_path(run, 'repository-after.json'))
        process_path = run / 'transport/process.json'
        if (process_path.exists() and same_process(read_json(process_path))
                or not execution.get('cleanup_complete')
                or not recoverable_failure(outcome.get('controller'), execution)
                or outcome.get('engineering') is not None
                or outcome.get('transport') != execution.get('outcome')
                or req['authority'] not in {'read-only', 'context-only', 'scoped-write'}
                or req['stage'] != state['stage'] or req['activity'] != [project, kind, activity]
                or req['digest'] != digest({k: v for k, v in req.items() if k != 'digest'})
                or not any(d.get('action') == 'approve-run' and d.get('run') == run_id
                           and d.get('request') == req['digest'] for d in state['decisions'])
                or not evidence.get('git_unchanged') or evidence.get('changes') != []
                or after != req['repository_before']):
            raise HarnessError('Stage recovery requires approved provenance, established termination and verified unchanged repository')
        profile = self.profile(project)
        repo = None if kind == 'operational-guidance' else codex_repository(profile)
        observed = direct_snapshot(repo) if repo else {}
        if observed != after or (repo and str(repo) != req['repo']):
            raise HarnessError('Repository changed; mandatory repository reconciliation required')
        self._inputs(root, state)  # Verify retained engineering document hashes.
        process = load_process(self.process_root, kind)
        if process['digest'] != state['process_hash'] and plan_accepted(state):
            raise HarnessError('Reviewed process changed; reassessment required before recovery')
        preview = {'activity': [project, kind, activity], 'run': run_id, 'stage': state['stage'],
                   'approval_version': state['approval_version'], 'repository': observed,
                   'execution': execution, 'request_digest': req['digest'],
                   'outcome': outcome,
                   'evidence_digest': digest({'outcome': outcome, 'changes': evidence, 'after': after}),
                   'previous_process': state['process_hash'], 'current_process': process['digest'],
                   'effect': 'Preserve plan, reports, findings, Git preparation and stage. Adopt the displayed current process. Unsuccessful output stays unaccepted; a new specialist invocation requires separate approval.'}
        preview['digest'] = digest(preview)
        return preview

    def recover_response(self, project, kind, activity, expected_digest, reason):
        if not reason.strip():
            raise HarnessError('Manager recovery rationale required')
        profile = self.profile(project)
        with self.repository_guard(profile['repo']):
            preview = self.response_recovery_preview(project, kind, activity)
            if expected_digest != preview['digest']:
                raise HarnessError('Response recovery preview became stale')
            root, state = self._command_state(project, kind, activity)
            record = {**preview, 'at': now(), 'reason': reason, 'action': 'recover-response'}
            write_json(root / ('evidence/response-recovery-' + uid() + '.json'), record)
            state['decisions'].append(record)
            state['process_hash'] = preview['current_process']
            state['reconciliation_required'] = False
            state['active_run'] = None
            state.pop('response_recovery_run', None)
            state.pop('process_stop_confirmation', None)
            state['status'] = 'awaiting'
            state['message'] = 'Manager recovered the unchanged stage; new invocation approval required'
            self.event(state, 'response-recovered', run=preview['run'], reason=reason)
            self.save(root, state)

    def plan_bypass_preview(self, project, kind, activity):
        root, state = self._command_state(project, kind, activity)
        if (kind != 'engineering' or state['stage'] != 'plan-review' or state['status'] != 'awaiting'
                or state.get('reconciliation_required') or state.get('git_operation_pending')):
            raise HarnessError('Plan review bypass requires an awaiting plan review with recovery complete')
        self._inputs(root, state)
        if 'implementation-plan.md' not in state['artifacts']:
            raise HarnessError('Implementation plan required')
        if any(f['stage'] == 'plan-review' for f in unresolved(state)):
            raise HarnessError('Outstanding material plan findings prevent bypass; review individual findings first')
        snapshot = self.repo_state(self.profile(project), kind)
        if snapshot != state['expected_snapshot']:
            raise HarnessError('Repository changed; inspect and reconcile before plan acceptance')
        preview = {'activity': [project, kind, activity], 'approval_version': state['approval_version'],
                   'plan': state['artifacts']['implementation-plan.md'], 'scope': state['scope'],
                   'scope_roots': state.get('scope_roots', []), 'adopted_paths': state.get('adopted_paths', []),
                   'findings': state['findings'], 'direction': state.get('direction', []),
                   'commands': state.get('proposed_test_commands', []), 'repository': snapshot,
                   'current_process': load_process(self.process_root, kind)['digest'],
                   'binding': self._plan_binding(state, self.context(project)),
                   'effect': 'Independent review skipped by the Manager. Accept this plan and validation proposal; Git preparation and implementation invocation still need separate approval.'}
        preview['digest'] = digest(preview)
        return preview

    def bypass_plan_review(self, project, kind, activity, expected_digest, reason):
        if not reason.strip():
            raise HarnessError('Manager plan review bypass rationale required')
        preview = self.plan_bypass_preview(project, kind, activity)
        if preview['digest'] != expected_digest:
            raise HarnessError('Plan review bypass preview became stale')
        root, state = self._command_state(project, kind, activity)
        record = {**preview, 'at': now(), 'reason': reason, 'action': 'skip-plan-review', 'status': 'skipped-by-manager'}
        state['decisions'].append(record)
        state.setdefault('plan_review_decisions', []).append(record)
        state['plan_reviewed'] = False
        state['plan_review_disposition'] = 'skipped-by-manager'
        state['process_hash'] = preview['current_process']
        state['plan_binding'] = self._plan_binding(state, self.context(project))
        references = self.validation_options(state)['references']
        state['reviewed_validation'] = {'commands': preview['commands'], 'references': references,
                                      'provenance': 'Manager accepted validation proposal; independent plan review skipped',
                                      'at': now(), 'reason': reason}
        state['stage'], state['status'] = 'implementation', 'awaiting'
        state['message'] = 'Plan accepted; independent plan review skipped by Manager. Prepare Git and approve implementation separately.'
        self.event(state, 'plan-review-skipped', reason=reason)
        self.save(root, state)

    def reconcile(self, project, kind, activity, expected_digest, reason):
        """Explicit adoption for replanning, never automatic repair or continuation."""
        if not reason.strip():
            raise HarnessError("Owner reconciliation reason required")
        preview = self.reconciliation_preview(project, kind, activity)
        if expected_digest != preview["digest"]:
            raise HarnessError("Repository reconciliation preview became stale")
        root, state = self._command_state(project, kind, activity)
        path = "evidence/reconciliation-" + uid() + ".json"
        write_json(root / path, {**preview, "reason": reason})
        state.setdefault("owner_inputs", []).append({"evidence": path, "reason": reason,
                                                      "changes": preview["owner_input_changes"]})
        state["protected"] = sorted(set(state["protected"]) | {r["path"] for r in preview["owner_input_changes"] or []})
        state["expected_native_snapshot"] = preview["repository"]
        state["expected_snapshot"] = self.repo_state(self.profile(project), kind)
        state["reconciliation_required"] = False
        state.pop("reconciliation_cause", None)
        state.pop("process_stop_confirmation", None)
        state["active_run"] = None
        state["plan_reviewed"] = False
        state.pop('plan_review_disposition', None)
        state["plan_binding"] = None
        state["status"] = "blocked"
        self.event(state, "owner-reconciled", reason=reason, snapshot=preview["repository"].get("digest"))
        self.save(root, state)
        self.replan(project, kind, activity, "Owner reconciled repository: " + reason)

    def _check_result(self, s, req, result):
        stage = req["stage"]
        existing = {f["id"]: f for f in s["findings"]}
        for f in result.get("findings", []):
            if f["id"] in existing:
                raise HarnessError("Finding IDs cannot be reused")
        for fid in result.get("resolved", []):
            if fid not in existing:
                raise HarnessError("Resolution refers to unknown finding")
            if existing[fid]['status'] == 'resolved':
                continue  # Historical confirmation must never rewrite the original resolution.
            if existing[fid]['status'] != 'open':
                raise HarnessError("Resolution refers to closed finding")
            if stage == "plan-review" and existing[fid]["stage"] != "plan-review":
                raise HarnessError("Plan review cannot resolve implementation findings")
            manager_direction = (existing[fid].get('origin') == 'Factory Manager' and not existing[fid]['paths']
                                 and not direct_correction(existing[fid]))
            if stage != "plan-review" and existing[fid]["decision"] != "approve" and not manager_direction:
                raise HarnessError("Cannot resolve an unapproved finding")
        pending = [f for f in unresolved(s) if f["id"] not in result.get("resolved", []) and (stage != "plan-review" or f["stage"] == "plan-review")]
        pending += [f for f in result.get("findings", []) if f["kind"] in BLOCKERS]
        if stage == 'acceptance':
            pending += [f for f in unresolved_direct_corrections(s) if f['id'] not in result.get('resolved', [])]
            if s.get('purpose') == 'hygiene':
                pending += [f for f in s['findings'] if active_finding(f) and f['id'] not in result.get('resolved', [])]
        if result["outcome"] == "ready" and pending:
            raise HarnessError("Reviewer claims readiness while mandatory findings remain unresolved")
        if result["outcome"] == "changes-required" and not (result.get("findings") or pending):
            raise HarnessError("Changes-required outcome needs evidence-backed findings")
        if stage == 'planning':
            roots = result.get('scope_roots', [])
            adopted = result.get('adopted_paths', [])
            if any(not engineering_path(path) for path in [*result['scope'], *roots, *adopted]):
                raise HarnessError('Plan scope includes a protected environment or fixture identity')
            if adopted and not req.get('engineering_autonomy'):
                raise HarnessError('Only native planning may propose adoption of existing work')
            owner = set(req.get('owner_paths', s['protected']))
            if set(adopted) - owner or any(not in_scope(path, result['scope'], roots) for path in adopted):
                raise HarnessError('Propose adoption only for existing owner paths inside the engineering scope')
            if set(result['scope']) & (owner - set(adopted)):
                raise HarnessError('Proposed plan overlaps pre-existing dirty files without explicit adoption')

    @staticmethod
    def _plan_binding(s, context):
        record = {"requirements": s["requirements_hash"], "process": s["process_hash"],
                       "plan": s["artifacts"]["implementation-plan.md"]["sha256"], "scope": s["scope"],
                       "context": context, "feedback": s["feedback"]}
        # Legacy reviewed plans without new scope or direction fields keep the same binding.
        for field in ('scope_roots', 'adopted_paths', 'direction'):
            value = s.get(field, [])
            if field == 'direction':
                value = [item for item in value if item['kind'] != 'future' and item.get('handling') not in {'context', 'ordinary'}]
            if value:
                record[field] = value
        return digest(record)

    def _complete(self, root, s, req, result, run_id, after):
        s.pop('manager_review', None)
        if s['kind'] == 'documentation' and s.get('delivery_commit'):
            s.setdefault('previous_document_commits', []).append(s.pop('delivery_commit'))
        stage = req["stage"]
        hygiene = s.get('purpose') == 'hygiene'
        assessment = hygiene and stage == 'independent-review'
        for f in result.get("findings", []):
            finding = {**f, "stage": stage, "status": "open", "decision": "pending", "run": run_id}
            if hygiene:
                reason = ('Complete the assessment before commissioning a correction.'
                          if assessment and result['outcome'] == 'needs-clarification'
                          else self._hygiene_correction_block(s, req, finding, assessment))
                if reason:
                    finding['correction_block'] = reason
            s["findings"].append(finding)
        for f in s["findings"]:
            if f["id"] in result.get("resolved", []) and f['status'] != 'resolved':
                f["status"] = "resolved"
                f["resolution_run"] = run_id
        for name, content in result["artifacts"].items():
            path = f"reports/{run_id}/{name}"
            labelled = (PROVENANCE_MARKERS[0] if 'execution' in req else PROVENANCE_MARKERS[1]) + '\n\n' + document_body(content)
            if stage in {"plan-review", "independent-review", "acceptance", "doc-review", "guide-review"}:
                associated = s["findings"] if stage in {"acceptance", "doc-review", "guide-review"} else [f for f in s["findings"] if f["run"] == run_id or f.get("resolution_run") == run_id]
                labelled += self.finding_summary(associated)
            write_text(root / path, labelled)
            s["artifacts"][name] = {"path": path, "sha256": sha(labelled.encode()), "run": run_id, "source": after["digest"] if after else None}
        if stage == "planning":
            s["scope"] = result["scope"]
            s['scope_roots'] = result.get('scope_roots', [])
            s['adopted_paths'] = result.get('adopted_paths', [])
            s["plan_reviewed"] = False
            s.pop('plan_review_disposition', None)
            s.pop('validation_selection', None)
            s.pop('reviewed_validation', None)
            s['proposed_test_commands'] = result.get('proposed_test_commands', [])
        if stage == "plan-review" and result["outcome"] == "ready":
            s["plan_reviewed"] = True
            s['plan_review_disposition'] = 'independently-reviewed'
            s["plan_binding"] = self._plan_binding(s, req["context"])
            s['reviewed_validation'] = {'commands': result.get('reviewed_test_commands', []),
                'references': {n: s['artifacts'][n] for n in ('implementation-plan.md', 'plan-review.md')},
                'provenance': 'Structured planner proposal assessed by independent plan reviewer', 'run': run_id}
        if stage in {'doc-review', 'guide-review'} and result['outcome'] == 'ready':
            s['document_reviews'] = {name: {'sha256': rec['sha256'], 'path': rec['path'], 'run': run_id}
                                     for name, rec in s['artifacts'].items() if name in {'guide.md', 'tutorial.md', 'example.md'}}
            s.pop('manager_review', None)
        s["expected_snapshot"] = after
        s["message"] = result.get("summary", "Review the new report")
        if stage == 'acceptance' and result['outcome'] == 'ready' and 'execution' in req:
            s['delivery_review'] = {'run': run_id, 'paths': req['delivery_paths'], 'snapshot': req['repository_before']['digest'],
                                    'context': digest(req['context'])}
        target = req["transitions"][result["outcome"]]
        s.pop('clarification_request', None)
        if result['outcome'] == 'needs-clarification':
            s['clarification_request'] = {'run': run_id, 'stage': stage, 'summary': result.get('summary', ''),
                                          'artifacts': copy.deepcopy(s['artifacts'])}
            if result.get('manager_requests'):
                s['clarification_request'].update(manager_request(result['manager_requests'][0]), structured=True,
                    environment_revision=req.get('development_environment', {}).get('revision',0))
        if assessment and result['outcome'] in {'ready', 'changes-required'}:
            s['hygiene_review'] = {'run': run_id, 'context': digest(req['context'])}
            eligible = [f for f in s['findings'] if f['run'] == run_id and correction_available(f)]
            verified_paths = {path for finding in eligible for path in finding['paths']}
            s['scope'] = sorted(set(s['scope']) | verified_paths)
            for finding in unresolved(s):
                if finding['paths'] and set(finding['paths']) <= verified_paths:
                    finding.pop('correction_block', None)
            target = 'correction' if correction_decisions_pending(s) else 'acceptance'
        if stage == 'correction' and result['outcome'] == 'completed' and s.pop('initial_review_pending', False):
            target = 'independent-review'
        if target in {"blocked", "human-action", "ready-to-close"}:
            s["status"] = target
            if target == "blocked" and result["outcome"] == "changes-required":
                # Preserve the reviewed next stage for explicit resume, not the reviewer that just ran.
                s["stage"] = CONTRACTS[stage][3]["changes-required"]
        else:
            s["stage"] = target
            s["status"] = "awaiting"

    @staticmethod
    def _hygiene_correction_block(state, request, finding, assessment):
        paths = finding['paths']
        if assessment and finding['kind'] != 'risk':
            return 'Assessment only. A correction requires a verified finding and reviewed paths.'
        if assessment and not any(request['snapshot']['files'].get(path) for path in paths):
            return 'A verified correction requires at least one existing source path.'
        if not paths or any(not engineering_path(path) or path in request['protected'] for path in paths):
            return 'The finding needs authority beyond the protected project boundary.'
        if not assessment and not set(paths) <= set(state['scope']):
            return 'The finding needs additional paths. Reassess the scope before commissioning a correction.'
        try:
            for path in paths:
                safe_path(Path(request['repo']), path, allow_missing=True)
        except HarnessError:
            return 'The finding needs exact file paths within the registered project.'
        return ''

    @staticmethod
    def finding_summary(findings):
        content = "\n\n## Finding-resolution summary\n"
        if not findings:
            return content + "\nNo associated findings recorded.\n"
        for f in findings:
            content += (f"\n### {f['id']} — {f['kind']}\n"
                        f"\nEvidence: {f['evidence']}\n\nImpact: {f['impact']}\n"
                        f"\nRecommendation: {f['recommendation']}\n"
                        f"\nStatus: {finding_status(f)}; Decision: {f['decision']}\n"
                        f"\nReason: {f.get('reason') or 'Not recorded'}\n"
                        f"\nDecision time: {f.get('decided_at') or 'Not recorded'}\n")
            if f.get('correction_risk'):
                content += f"\nCorrection implications: {f['correction_risk']}\n"
            if f.get('correction_block'):
                content += f"\nCorrection authority: {f['correction_block']}\n"
        return content

    def _review_again(self, s):
        # A pause suspends the workflow; it must not preserve stale acceptance.
        paused = s["status"] == "paused"
        status = s.get("paused_from") if paused else s["status"]
        if status == "ready-to-close":
            if paused:
                s["paused_from"] = "awaiting"
            else:
                s["status"] = "awaiting"
            s["stage"] = "acceptance" if s["kind"] == "engineering" else "doc-review"
            s["message"] = "Review inputs changed; fresh independent review required"

    def decide(self, project, kind, activity, fid, decision, reason="", *, addresses_blocking=False):
        root, s = self._command_state(project, kind, activity)
        if s["status"] in FINAL | {"paused", "blocked", "awaiting-requirements"}:
            raise HarnessError("Finding decisions require an active review")
        if decision not in {"approve", "reject", "defer", "accept-risk"}:
            raise HarnessError("Invalid decision")
        if type(addresses_blocking) is not bool or decision == 'approve' and addresses_blocking:
            raise HarnessError('Only a Manager disposition may address blocking implications')
        addressed = decision == 'accept-risk' or addresses_blocking
        if addressed and not reason.strip():
            raise HarnessError('Addressing blocking implications requires a rationale accepting the consequences within current authority')
        f = next((f for f in s["findings"] if f["id"] == fid and f["status"] == "open"), None)
        if f is None:
            raise HarnessError("No open finding with that ID")
        if decision == "approve" and not correction_available(f):
            raise HarnessError(f.get('correction_block') or "Optional/unrelated work requires separately approved scope")
        if f["decision"] == decision and bool(f.get('blocking_addressed')) == addressed:
            raise HarnessError("This finding decision is already recorded")
        previous = f["decision"]
        if previous != "pending" and not reason.strip():
            raise HarnessError("Changing a decision requires a reason")
        f["decided_at"] = now()
        f["decision"] = decision
        f["reason"] = reason
        f['blocking_addressed'] = addressed
        s["decisions"].append({"action": "finding", "id": fid, "decision": decision, "previous": previous,
                               'blocking_addressed': addressed, "reason": reason, "at": f["decided_at"]})
        if f["stage"] == "plan-review" and plan_accepted(s):
            s["plan_reviewed"] = False
            s.pop('plan_review_disposition', None)
            s['plan_binding'] = None
            s['stage'], s['status'] = 'plan-review', 'awaiting'
            s["message"] = "Plan finding decision changed; explicitly accept or review the plan again"
        # A rejected review can propose planning. A Manager disposition can retain
        # that same plan, but never resurrect a plan after a replan or a replacing run.
        last_step = next((e for e in reversed(s['events']) if e['action'] in
                          {'run-started', 'run-completed', 'replan'} and e.get('stage') != 'clarification'), {})
        if (f['stage'] == 'plan-review' and manager_disposed(f) and s['stage'] == 'planning'
                and last_step.get('action') == 'run-completed' and last_step.get('stage') == 'plan-review'
                and last_step.get('outcome') == 'changes-required'
                and not any(item['stage'] == 'plan-review' for item in unresolved(s))):
            s['stage'], s['status'] = 'plan-review', 'awaiting'
            s['message'] = 'Manager addressed plan findings; explicitly accept the existing plan or commission review'
        self._review_again(s)
        if decision == 'approve' and s.get('purpose') == 'hygiene' and s.get('hygiene_review'):
            s['stage'], s['status'] = 'correction', 'awaiting'
            s['message'] = 'Review and authorise the selected hygiene corrections'
        self.save(root, s)

    def replan(self, project, kind, activity, reason, requirements=None, *, objective=None, documents=(), instructions=None):
        if not reason.strip():
            raise HarnessError("A revision reason is required")
        root, s = self._command_state(project, kind, activity)
        if s.get("reconciliation_required"):
            raise HarnessError("Explicit owner repository reconciliation required before replan")
        if s["status"] in {"abandoned", "paused", "awaiting-requirements"}:
            raise HarnessError("Resume or seal first; create a new activity after abandonment")
        if s["status"] == "closed" and kind != "documentation":
            raise HarnessError("Create a new activity after closure")
        revision = requirements is not None or objective is not None or bool(documents)
        if revision:
            text, prepared = self._brief(requirements, objective, documents)
        else:
            text = read_text(root / "requirements.md")
        if not text.strip():
            raise HarnessError("Empty requirements")
        if not revision and sha(text.encode()) != s["requirements_hash"]:
            raise HarnessError("Changed requirements must be supplied explicitly via revise")
        if s.get("expected_native_snapshot"):
            observed = direct_snapshot(codex_repository(self.profile(project)))
            if observed != s["expected_native_snapshot"]:
                self._repository_drift(root, s, "Unexpected repository or Git metadata change before replan")
        snap = self.repo_state(self.profile(project), kind)
        proc = load_process(self.process_root, kind)
        if revision:
            self._seal(root, s, text, reason)
            if prepared:
                s.setdefault('documents', []).extend(retain_documents(root, prepared, revision=s['revision']))
        if snap:
            old = s["expected_snapshot"]
            drift = set(snap["dirty"]) if not old else {k for k in set(snap["files"]) | set(old["files"]) if snap["files"].get(k) != old["files"].get(k)} | (set(snap["dirty"]) - set(old["dirty"]))
            s["protected"] = sorted(set(s["protected"]) | drift)
        self._reset_plan(s, proc, snap, reason)
        direction_text = reason if instructions is None else instructions
        if not revision and direction_text.strip():
            s.setdefault('direction', []).append({'id': uid(), 'at': now(), 'kind': 'revision',
                'origin': 'Manager', 'text': direction_text, 'run': s['runs'][-1]['id'] if s['runs'] else None})
        s.pop('clarification_request', None)
        self.save(root, s)

    def _reset_plan(self, s, proc, snap, reason):
        s["expected_snapshot"] = snap
        s["stage"] = proc["definition"]["start"]
        s["status"] = "awaiting"
        s["process_hash"] = proc["digest"]
        s["plan_reviewed"] = False
        s.pop('plan_review_disposition', None)
        s["plan_binding"] = None
        if s.get('purpose') != 'hygiene':
            s["scope"] = []
        s['scope_roots'] = []
        s['adopted_paths'] = []
        s.pop('delivery_review', None)
        s.pop('initial_review_pending', None)
        s.pop('manager_review', None)
        s["message"] = ("Replanning; previous outputs retained, no source changes undone" if s['kind'] == 'engineering'
                        else 'Guide revision requested; previous outputs retained' if s['kind'] == 'operational-guidance'
                        else 'Documentation revision requested; previous outputs retained')
        if s.get('purpose') == 'hygiene':
            s['stage'] = 'independent-review'
            s.pop('hygiene_review', None)
            s['message'] = 'Fresh read-only hygiene assessment required'
            for finding in s['findings']:
                if finding['status'] == 'open' and finding['decision'] != 'approve' and finding['kind'] not in BLOCKERS:
                    finding['correction_block'] = 'Superseded for correction by a new assessment.'
        self.event(s, "replan", reason=reason, revision=s["revision"])

    def pause(self, project, kind, activity, reason=""):
        root, s = self._command_state(project, kind, activity)
        if s["status"] in FINAL or s["status"] == "paused":
            raise HarnessError("Cannot pause from this state")
        s["paused_from"] = s["status"]
        s["status"] = "paused"
        self.event(s, "paused", reason=reason)
        self.save(root, s)

    def resume(self, project, kind, activity, reason):
        root, s = self._command_state(project, kind, activity)
        if s.get("reconciliation_required"):
            raise HarnessError("Explicit owner repository reconciliation required before resume")
        if s['status']=='blocked' and self.clarification(s):
            raise HarnessError('Resolve the outstanding clarification through its response or human-action controls')
        if not reason.strip() or s["status"] not in {"paused", "blocked"}:
            raise HarnessError("Resume requires paused/blocked activity and reason")
        s["status"] = s.pop("paused_from", "awaiting") if s["status"] == "paused" else "awaiting"
        s["message"] = "Resumed by owner; new approval required for any run"
        self.event(s, "resumed", reason=reason)
        self.save(root, s)

    def note(self, project, kind, activity, text, question=False, review=False):
        root, s = self._command_state(project, kind, activity)
        if s["status"] in FINAL or s["status"] in {"paused", "blocked", "awaiting-requirements"}:
            raise HarnessError("Resume/seal before adding feedback, or create a new activity")
        if not text.strip():
            raise HarnessError("Empty observation or feedback")
        if question or review:
            if kind != "operational-guidance" or s["status"] != "human-action":
                raise HarnessError("Operational assistance requires a reviewed guide and human-action state")
            s["stage"] = "guide-review" if review else "assistance"
            s["status"] = "awaiting"
        s["notes"].append({"at": now(), "origin": "human-reported; redact secrets before submitting", "text": text, "question": question})
        self.event(s, "observation-recorded")
        self.save(root, s)

    def feedback(self, project, kind, activity, text, *, document=None, revision=None, anchor=""):
        root, s = self._command_state(project, kind, activity)
        if s["status"] in FINAL or not text.strip():
            raise HarnessError("Feedback requires an active activity and nonempty text")
        entry = {"id": uid(), "at": now(), "text": text, "stage": s["stage"], "disposition": "open"}
        if document is not None:
            if sha(read_text(safe_path(root, document)).encode()) != revision:
                raise HarnessError("Feedback document revision changed")
            entry.update(document=document, revision=revision, anchor=anchor, disposition="open")
        s["feedback"].append(entry)
        self.event(s, "feedback", feedback=entry["id"], text=text, document=document, anchor=anchor)
        if kind == 'engineering' and s['stage'] in {'plan-review', 'implementation'} and not s.get('reconciliation_required'):
            proc = load_process(self.process_root, kind)
            paused = s['status'] == 'paused'
            self._reset_plan(s, proc, s['expected_snapshot'], 'Manager feedback on the proposed engineering')
            if paused:
                s['status'], s['paused_from'] = 'paused', 'awaiting'
        self._review_again(s)
        self.save(root, s)

    def add_direction(self, project, kind, activity, category, text, *, filename='', encoded='', documents=()):
        root, s = self._command_state(project, kind, activity)
        if (s['status'] in FINAL or category not in {'clarification', 'correction', 'scope', 'future'}
                or kind != 'engineering' and category != 'clarification'
                or not text.strip() or len(text) > 16000):
            raise HarnessError('Enter direction for an active engineering activity (up to 16,000 characters)')
        text = text.strip()
        hygiene = s.get('purpose') == 'hygiene'
        selected = [f['id'] for f in s['findings'] if active_finding(f)] if hygiene else []
        if category == 'correction' and (s['status'] in {'paused', 'blocked', 'awaiting-requirements'}
                or s.get('reconciliation_required') or s.get('git_operation_pending')
                or not (s.get('hygiene_review') and selected if hygiene else plan_accepted(s))
                or s['stage'] not in {'implementation', 'independent-review', 'correction', 'acceptance'}):
            raise HarnessError('Select a verified hygiene finding before directing a correction' if hygiene else
                               'Request an ordinary correction once the engineering scope is reviewed and the activity is active')
        entry = {'id': uid(), 'at': now(), 'kind': category, 'text': text}
        direction = s.setdefault('direction', [])
        if category != 'future' and (sum(len(item['text']) for item in direction if item['kind'] != 'future') + len(text) > 128000):
            raise HarnessError('Direction exceeds the bounded activity input size')
        if encoded:
            documents = [*encoded_documents([{'name': filename, 'data': encoded}]), *documents]
        if documents:
            entry['documents'] = retain_documents(root, prepare_documents(documents))
        if category == 'correction':
            entry['handling'] = 'ordinary'
            if hygiene:
                entry['findings'] = selected
                s['stage'], s['status'] = 'correction', 'awaiting'
                s['message'] = 'Review and authorise the directed hygiene corrections'
                s.pop('delivery_review', None)
            elif s['stage'] != 'implementation':
                finding = self._record_manager_correction(s, text, text, 'Resolve the Manager’s reported issue', 'risk')
                entry['finding'] = finding['id']
        elif category == 'clarification':
            entry['handling'] = 'context'
        direction.append(entry)
        if category == 'scope' and s['status'] != 'awaiting-requirements':
            s['plan_reviewed'], s['plan_binding'] = False, None
            s.pop('plan_review_disposition', None)
            if not s.get('reconciliation_required'):
                paused = s['status'] == 'paused'
                self._reset_plan(s, load_process(self.process_root, kind), s['expected_snapshot'], 'New Manager direction')
                if paused:
                    s['status'], s['paused_from'] = 'paused', 'awaiting'
        elif category == 'clarification':
            self._review_again(s)
        self.event(s, 'direction-added', id=entry['id'], category=category, text=entry['text'])
        self.save(root, s)

    def _record_manager_correction(self, state, evidence, impact, resolution, severity, *, selected=True):
        finding = {'id': 'owner-' + uid(), 'kind': severity, 'evidence': evidence, 'impact': impact,
                   'recommendation': resolution, 'paths': [], 'stage': 'owner', 'status': 'open',
                   'decision': 'approve' if selected else 'pending', 'run': None, 'origin': 'Factory Manager',
                   'direct_correction': True}
        state['findings'].append(finding)
        if selected:
            finding['reason'] = 'Manager requested a correction within the reviewed outcome'
            finding['decided_at'] = now()
            state['decisions'].append({'action': 'finding', 'id': finding['id'], 'decision': 'approve',
                                       'previous': 'pending', 'reason': finding['reason'], 'at': finding['decided_at']})
        if state['stage'] == 'independent-review':
            state['initial_review_pending'] = True
        state['stage'], state['status'] = 'correction', 'awaiting'
        state['message'] = 'Review and authorise the requested correction'
        state.pop('delivery_review', None)
        return finding

    def owner_finding(self, project, kind, activity, evidence, impact, resolution, paths, severity):
        root, s = self._command_state(project, kind, activity)
        if s.get('purpose') == 'hygiene':
            raise HarnessError('Provide the observation as direction for independent hygiene assessment')
        if (kind != 'engineering' or s['status'] not in {'awaiting', 'ready-to-close'}
                or s['stage'] not in {'independent-review', 'correction', 'acceptance'}
                or severity not in {'blocker', 'risk'}
                or any(not value.strip() or len(value) > 8000 for value in (evidence, impact, resolution))):
            raise HarnessError('Record a finding during implementation review with evidence, impact and a requested outcome')
        paths = sorted(set(paths))
        if any(not engineering_path(path) for path in paths):
            raise HarnessError('Finding includes an unsafe engineering path')
        if not paths and plan_accepted(s) and not s.get('reconciliation_required'):
            finding = self._record_manager_correction(s, evidence, impact, resolution, severity, selected=False)
            self.event(s, 'owner-finding', id=finding['id'], text=evidence)
            self.save(root, s)
            return
        finding = {'id': 'owner-' + uid(), 'kind': severity, 'evidence': evidence, 'impact': impact,
                   'recommendation': resolution, 'paths': paths, 'stage': 'owner', 'status': 'open',
                   'decision': 'pending', 'run': None, 'origin': 'Factory Manager'}
        s['findings'].append(finding)
        # If the Manager cannot locate the source or the fix needs new authority,
        # ask the Factory to assess and plan it before any writing.
        if not paths or any(not in_scope(path, s['scope'], s.get('scope_roots', [])) for path in paths):
            self._reset_plan(s, load_process(self.process_root, kind), s['expected_snapshot'], 'Assess Manager finding')
        elif s['stage'] != 'independent-review':
            s['stage'], s['status'] = 'correction', 'awaiting'
            s['message'] = 'Review the Manager finding and select corrections to commission'
        self.event(s, 'owner-finding', id=finding['id'], text=evidence)
        self.save(root, s)

    def feedback_disposition(self, project, kind, activity, feedback_id, disposition, reason):
        root, s = self._command_state(project, kind, activity)
        if s["status"] in FINAL or disposition not in {"resolved", "deferred", "open"} or not reason.strip():
            raise HarnessError("Feedback status requires an active activity, valid decision and reason")
        entry = next((f for f in s["feedback"] if f.get("id") == feedback_id), None)
        if entry is None:
            raise HarnessError("Unknown feedback entry")
        if entry.get("disposition", "open") == disposition:
            raise HarnessError("This feedback status is already recorded")
        entry["disposition"] = disposition
        entry["reason"] = reason
        entry["decided_at"] = now()
        # Resolving/deferring is owner bookkeeping. Reopening a concern changes
        # acceptance input; bookkeeping never clears an already pending review.
        if disposition == "open":
            self._review_again(s)
        s["decisions"].append({"at": now(), "action": "feedback-disposition", "id": feedback_id, "decision": disposition, "reason": reason})
        self.event(s, "feedback-disposition")
        self.save(root, s)

    def proceed(self, project, kind, activity, reason):
        """Owner can decline optional corrections, but not bypass mandatory findings."""
        root, s = self._command_state(project, kind, activity)
        if not reason.strip() or s["status"] != "awaiting" or s["stage"] not in {"correction", "doc-revision"}:
            raise HarnessError("No optional correction decision is pending")
        if unresolved(s) or correction_decisions_pending(s):
            raise HarnessError("Decide all open findings; mandatory or approved corrections cannot be bypassed")
        if s["stage"] == "correction":
            s["stage"] = "independent-review" if s.pop('initial_review_pending', False) else "acceptance"
        else:
            # Require a fresh independent review after declining recommendations.
            s["stage"] = "doc-review"
        s["message"] = "Owner declined nonmandatory work; independent acceptance still required"
        s["decisions"].append({"at": now(), "action": "proceed", "reason": reason})
        self.event(s, "optional-work-declined")
        self.save(root, s)

    def close(self, project, kind, activity, reason, abandon=False):
        root, s = self._command_state(project, kind, activity)
        if not reason.strip() or s["status"] in FINAL:
            raise HarnessError("Closure requires an active activity and an owner outcome")
        if not abandon:
            expected = "human-action" if kind == "operational-guidance" else "ready-to-close"
            if s["status"] != expected or unresolved(s):
                raise HarnessError("Not ready for acceptance; unresolved blockers or required review")
            self._inputs(root, s)
            manager = s.get('manager_review')
            if manager and (manager['requirements'] != s['requirements_hash'] or
                            any(s['artifacts'].get(name) != rec for name, rec in manager['artifacts'].items())):
                raise HarnessError('Manager review no longer matches the current document revisions')
            if self.repo_state(self.profile(project), kind) != s["expected_snapshot"]:
                raise HarnessError("Source changed since final review; replan required")
            if load_process(self.process_root, kind)["digest"] != s["process_hash"]:
                raise HarnessError("Process changed since review; replan required")
            delivery = s.get('delivery_review')
            if kind == 'engineering' and delivery:
                observed = direct_snapshot(codex_repository(self.profile(project)))
                if (delivery['snapshot'] != observed['digest']
                        or delivery['run'] != s['artifacts'].get('acceptance-review.md', {}).get('run') and delivery['run'] is not None
                        or delivery['context'] != digest(self.context(project))):
                    raise HarnessError('Repository or project context changed after the acceptance review')
        status = "abandoned" if abandon else "closed"
        if not abandon:
            s['accepted_deliverables'] = {name: copy.deepcopy(rec) for name, rec in s['artifacts'].items()
                                          if name in {'tutorial.md', 'example.md', 'guide.md'}}
        acceptance = s['artifacts'].get('acceptance-review.md', {})
        run = next((r for r in s['runs'] if r['id'] == acceptance.get('run')), {})
        evidence = ('See the independent acceptance report for observed verification and limitations.'
                    if run.get('provider') == 'codex-restricted' else
                    'See the recorded native reports for observed verification and limitations.'
                    if any(r.get('provider') == 'codex-restricted' for r in s['runs']) else
                    'See the recorded reports. Simulated results do not establish engineering readiness.')
        if s.get('manager_review'):
            evidence = ('Accepted following Manager review; independent review skipped by Manager decision. '
                        + s['manager_review']['reason'] + '\n\n' + evidence)
        content = f"# {status.title()}\n\nOwner decision: {reason}\n\nEvidence: {evidence}\n\n"
        if not abandon and kind == 'engineering' and s.get('delivery_review'):
            content += '## Proposed local commit\n\n' + ''.join(f'- `{path}`\n' for path in s['delivery_review']['paths'])
        content += self.finding_summary(s["findings"])
        path = f"reports/closure-{uid()}/closure-report.md"
        write_text(root / path, content)
        closed_at = now()
        s["artifacts"]["closure-report.md"] = {"path": path, "sha256": sha(content.encode()), "run": None, "source": None, "created": closed_at}
        s["status"] = status
        s["message"] = reason
        s["decisions"].append({"at": closed_at, "action": status, "reason": reason, "report": path})
        self.event(s, status, reason=reason, document=path)
        self.save(root, s)

    def git_preview(self, project, kind, activity, operation, *, keep_branch=False, message='', author_name='', author_email=''):
        root, s = self._command_state(project, kind, activity)
        pending = s.get('git_operation_pending')
        if (kind not in {'engineering', 'documentation'} or kind == 'documentation' and operation == 'prepare-git'
                or s.get('reconciliation_required') or s.get('document_delivery_pending')
                or bool(pending) != (operation == 'confirm-git-state')):
            raise HarnessError('Git operations require an eligible activity with established repository state')
        repo = codex_repository(self.profile(project))
        observed = direct_snapshot(repo)
        if operation != 'confirm-git-state' and (self.repo_state(self.profile(project), kind) != s['expected_snapshot'] or (
                s.get('expected_native_snapshot') and observed != s['expected_native_snapshot'])):
            raise HarnessError('Repository changed since review. Reconcile the current state before delivery.')
        if not observed.get('git_available', True):
            raise HarnessError('Git is unavailable. Install it locally before project preparation.')
        recovered = None
        author = None
        if operation == 'confirm-git-state':
            journal = read_json(safe_path(root, pending))
            original = journal['approved']
            before = original['repository']
            branch, paths = observed['branch'], original['paths']
            if observed_changes(before, observed) or (repo / '.git/index.lock').exists():
                raise HarnessError('Working files changed or Git remains locked. Inspect the retained operation evidence.')
            if original['operation'] == 'prepare-git':
                if observed['head'] != before['head'] or observed['index'] != before['index'] or branch not in {before['branch'], original['branch']}:
                    raise HarnessError('Git state does not match the approved preparation')
                recovered = {'operation': 'prepare-git', 'prepared': branch == original['branch'],
                             'initialised': before['git_metadata'] is None, 'journal': pending}
            else:
                commit = journal.get('commit')
                if branch != original['branch'] or observed['head'] not in {before['head'], commit}:
                    raise HarnessError('The current branch or commit does not match the approved delivery')
                published = commit is not None and observed['head'] == commit
                expected_index = dict(before['index'])
                if published:
                    for path in paths:
                        expected_index.pop(path, None)
                        entry = git_read(repo, 'ls-tree', '-z', commit, '--', ':(literal)' + path)
                        if entry:
                            metadata, _ = entry.rstrip(b'\0').split(b'\t', 1)
                            mode, _, oid = metadata.decode().split()
                            expected_index[path] = {'mode': mode, 'oid': oid}
                if observed['index'] != expected_index:
                    raise HarnessError('The staging area needs local inspection before confirming delivery')
                if not published:
                    def metadata_without_objects(snapshot):
                        return {name: value for name, value in snapshot['git_metadata'].items()
                                if name != 'objects' and not name.startswith('objects/')}
                    if metadata_without_objects(observed) != metadata_without_objects(before):
                        raise HarnessError('Git metadata changed beyond creating commit objects')
                recovered = {'operation': 'commit', 'commit': commit if published else None, 'journal': pending}
        elif operation == 'prepare-git':
            hygiene = s.get('purpose') == 'hygiene'
            if hygiene:
                if (s['status'] != 'awaiting' or s['stage'] != 'correction' or not s.get('hygiene_review')
                        or not any(active_finding(f) for f in s['findings'])):
                    raise HarnessError('Project preparation requires a selected verified hygiene finding')
                binding_valid = s['hygiene_review']['context'] == digest(self.context(project))
            elif s['status'] != 'awaiting' or s['stage'] != 'implementation' or not plan_accepted(s):
                raise HarnessError('Project preparation requires an independently reviewed engineering plan')
            else:
                binding_valid = s['plan_binding'] == self._plan_binding(s, self.context(project))
            self._inputs(root, s)
            if not binding_valid or load_process(self.process_root, kind)['digest'] != s['process_hash']:
                raise HarnessError('Reviewed inputs changed before Git preparation')
            if keep_branch and observed['branch'] in (None, 'HEAD'):
                raise HarnessError('A named branch is required to keep the current branch')
            branch = observed['branch'] if keep_branch else 'factory/' + activity
            paths = []
            if not keep_branch and observed['git_metadata'] and branch != observed['branch']:
                if git_read(repo, 'rev-parse', '--verify', '--quiet', 'refs/heads/' + branch, allowed=(0, 1)):
                    raise HarnessError('The proposed feature branch already exists. Select it locally and reconcile, or keep the current branch.')
        elif operation == 'commit':
            review = s.get('delivery_review', {})
            if (s['status'] != 'closed' or not review.get('paths') or s.get('delivery_commit')
                    or review['snapshot'] != observed['digest'] or not observed['git_metadata']
                    or review['context'] != digest(self.context(project))):
                raise HarnessError('Commit requires accepted, independently reviewed changes and the exact reviewed repository state')
            self._inputs(root, s)
            branch, paths = observed['branch'], review['paths']
            if branch == 'HEAD' or not message.strip() or len(message) > 2000 or '\0' in message:
                raise HarnessError('A named Git branch and a valid commit message are required')
            message = message.strip()
            if author_name or author_email:
                if (not author_name.strip() or not author_email.strip() or '@' not in author_email
                        or any(len(value) > 160 or any(ord(char) < 32 or char in '<>' for char in value)
                               for value in (author_name, author_email))):
                    raise HarnessError('Enter both a valid commit author name and email')
                author = {'name': author_name.strip(), 'email': author_email.strip()}
            for role in ('GIT_AUTHOR_IDENT', 'GIT_COMMITTER_IDENT'):
                try:
                    git_read(repo, 'var', role, author=author)
                except HarnessError:
                    raise HarnessError('Enter a commit author name and email, or configure the local repository identity before review') from None
        else:
            raise HarnessError('Unknown Git operation')
        preview = {'activity': [project, kind, activity], 'operation': operation, 'repo': str(repo),
                   'repository': observed, 'branch': branch, 'paths': paths,
                   'keep_branch': keep_branch, 'message': message, 'author': author, 'recovered': recovered,
                   'approval_version': s['approval_version']}
        return {**preview, 'digest': digest(preview)}

    def git_action(self, project, kind, activity, operation, expected_digest, **options):
        profile = self.profile(project)
        with self.repository_guard(profile['repo']):
            approved = self.git_preview(project, kind, activity, operation, **options)
            if approved['digest'] != expected_digest:
                raise HarnessError('Git approval became stale. Review the current proposal.')
            root, s = self._command_state(project, kind, activity)
            repo = codex_repository(profile)
            journal = root / 'evidence' / (operation + '-' + uid() + '.json')
            decision = {'at': now(), 'action': operation, 'request': approved['digest'],
                        'evidence': journal.relative_to(root).as_posix()}
            s['decisions'].append(decision)
            if operation == 'confirm-git-state':
                observed, recovered = approved['repository'], approved['recovered']
                if recovered['operation'] == 'prepare-git':
                    if recovered['prepared']:
                        s['git_preparation'] = {'branch': observed['branch'], 'initialised': recovered['initialised'],
                                                'evidence': decision['evidence']}
                    s['expected_snapshot'] = self.repo_state(profile, kind)
                    s['expected_native_snapshot'] = observed
                elif recovered['commit']:
                    s['delivery_commit'] = recovered['commit']
                    s['message'] = 'Accepted work committed locally as ' + recovered['commit'][:12]
                    s['expected_snapshot'] = self.repo_state(profile, kind)
                    s['expected_native_snapshot'] = observed
                elif observed['digest'] != s['delivery_review']['snapshot']:
                    s['delivery_review']['snapshot'] = observed['digest']
                s.pop('git_operation_pending')
                write_json(journal, {'approved': approved, 'status': 'confirmed'})
                self.event(s, 'git-state-confirmed', evidence=decision['evidence'])
                self.save(root, s)
                return s
            s['git_operation_pending'] = decision['evidence']
            write_json(journal, {'approved': approved, 'status': 'approved'})
            self.save(root, s)
            try:
                before = approved['repository']
                if operation == 'prepare-git':
                    prepare_git(repo, before, approved['branch'], keep_branch=approved['keep_branch'])
                    after = direct_snapshot(repo)
                    if (observed_changes(before, after) or before['index'] != after['index']
                            or before['head'] != after['head'] or after['branch'] != approved['branch']):
                        raise HarnessError('Unexpected source or Git state after preparation')
                    s['git_preparation'] = {'branch': after['branch'], 'initialised': before['git_metadata'] is None,
                                            'evidence': decision['evidence']}
                    s['expected_snapshot'] = self.repo_state(profile, kind)
                    s['expected_native_snapshot'] = after
                else:
                    def record(commit):
                        write_json(journal, {'approved': approved, 'status': 'commit-object-created', 'commit': commit})
                    commit = accepted_commit(repo, before, approved['paths'], approved['message'], record,
                                             author=approved['author'])
                    after = direct_snapshot(repo)
                    if after['head'] != commit or after['branch'] != approved['branch'] or observed_changes(before, after):
                        raise HarnessError('Unexpected source or Git state after commit')
                    other_paths = (set(before['index']) | set(after['index'])) - set(approved['paths'])
                    if any(before['index'].get(path) != after['index'].get(path) for path in other_paths):
                        raise HarnessError('Unrelated staged contents changed during delivery')
                    s['delivery_commit'] = commit
                    s['message'] = 'Accepted work committed locally as ' + commit[:12]
                    s['expected_snapshot'] = self.repo_state(profile, kind)
                    s['expected_native_snapshot'] = after
                write_json(journal, {'approved': approved, 'status': 'completed', 'after': after,
                                     'commit': s.get('delivery_commit') if operation == 'commit' else None})
            except (HarnessError, OSError) as exc:
                self.event(s, 'git-operation-needs-inspection', operation=operation, evidence=decision['evidence'], error=str(exc))
                self.save(root, s)
                raise HarnessError(f'{exc}. Inspect the Git operation evidence before taking another delivery action.') from exc
            s.pop('git_operation_pending', None)
            self.event(s, 'git-operation-completed', operation=operation, evidence=decision['evidence'])
            self.save(root, s)
            return s

    def transfer(self, project, activity, mapping, confirm):
        p = self.profile(project)
        if not p["repo"]:
            raise HarnessError("Transfer requires a repository")
        shared = private_root(Path(tempfile.gettempdir()) / f"n3-harness-locks-{os.getuid()}")
        with lock(shared / (digest(p["repo"]) + ".lock")):
            return self._transfer(project, activity, mapping, confirm)

    def _transfer(self, project, activity, mapping, confirm):
        root, s = self._command_state(project, "documentation", activity)
        p = self.profile(project)
        if s['status'] != 'closed' or s.get('git_operation_pending') or s.get('document_delivery_pending'):
            raise HarnessError('Transfer requires accepted documentation and completed delivery operations')
        before = self.repo_state(p, "documentation")
        if before != s["expected_snapshot"]:
            raise HarnessError("Documentation source baseline changed; refresh first")
        _, inputs = self._inputs(root, s)
        if not isinstance(mapping, dict) or not mapping or any(not isinstance(v, str) for v in mapping.values()) or len(set(mapping.values())) != len(mapping):
            raise HarnessError("Expected unique artifact-to-new-path mapping")
        changes = {}
        accepted = {}
        for artifact, path in mapping.items():
            if artifact not in {"tutorial.md", "example.md", "guide.md"} or artifact not in inputs:
                raise HarnessError("Only accepted documentation may be transferred")
            relative_path(path)
            if not path.endswith(".md") or safe_path(Path(p["repo"]), path, allow_missing=True).exists():
                raise HarnessError("Initial transfer permits new Markdown files only")
            changes[path] = inputs[artifact]
            accepted[artifact] = copy.deepcopy(s["artifacts"][artifact])
        repo = codex_repository(p)
        observed = direct_snapshot(repo)
        for path in changes:
            if (path in s['protected'] or not engineering_path(path)
                    or git_read(repo, 'check-ignore', '--no-index', '--', path, allowed=(0, 1))):
                raise HarnessError('Protected or ignored documentation destination')
        request = {"stage": "documentation-transfer", "activity": [project, "documentation", activity],
                   "approval_version": s.get("approval_version", 0), "artifacts": accepted,
                   "acceptance": copy.deepcopy(s["artifacts"]["closure-report.md"]),
                   "repo": p["repo"], "changes": changes, "snapshot": before["digest"], 'repository': observed,
                   'destination_state': {path: 'New file; no existing file will be overwritten' for path in changes}}
        if not confirm(request):
            return False
        root, current = self._command_state(project, "documentation", activity)
        if (current["status"] != "closed" or current.get("approval_version", 0) != request["approval_version"]
                or any(current["artifacts"].get(name) != rec for name, rec in accepted.items())
                or current["artifacts"].get("closure-report.md") != request["acceptance"]
                or self.profile(project) != p):
            raise HarnessError("Transfer approval became stale; review the new request")
        if self._inputs(root, current)[1] != inputs:
            raise HarnessError("Documentation changed after preview")
        run = root / "evidence" / "transfers" / uid()
        run.mkdir(parents=True)
        write_json(run / "approved-mapping.json", mapping)
        write_json(run / "request.json", request)
        s["decisions"].append({"at": now(), "action": "transfer", "mapping": mapping, "snapshot": before["digest"], "request": digest(request)})
        s['document_delivery_pending'] = run.relative_to(root).as_posix()
        self.save(root, s)
        deliver_document_files(repo, changes, observed, lambda j: write_json(run / 'application.json', j))
        after = direct_snapshot(repo)
        if (set(change['path'] for change in observed_changes(observed, after)) != set(changes)
                or any(after['files'].get(path, {}).get('sha256') != sha(content.encode()) for path, content in changes.items())
                or any(observed[key] != after[key] for key in ('git_metadata', 'head', 'branch', 'index'))):
            raise HarnessError('Unexpected repository changes during documentation delivery; inspect preserved delivery evidence')
        s["expected_snapshot"] = self.repo_state(p, "documentation")
        if s.get('expected_native_snapshot'):
            s['expected_native_snapshot'] = after
        previous = s.get('delivery_review', {}).get('paths', []) if not s.get('delivery_commit') else []
        s.pop('delivery_commit', None)
        s['delivery_review'] = {'paths': sorted(set(previous) | set(changes)), 'snapshot': after['digest'],
                                'context': digest(self.context(project)), 'run': None}
        s.setdefault('document_deliveries', []).append({'at': now(), 'artifacts': accepted, 'mapping': mapping,
                                                       'request': digest(request)})
        s.pop('document_delivery_pending', None)
        self.event(s, "documentation-transferred", paths=sorted(changes))
        self.save(root, s)
        return True

    def list_activities(self, project):
        self.profile(project)
        results = []
        for kind, group in GROUPS.items():
            folder = self.project_dir(project) / group
            if folder.exists():
                for path in sorted(folder.iterdir()):
                    if path.is_dir() and (path / "state.json").is_file():
                        _, state = self.state(project, kind, path.name)
                        results.append(state)
        return sorted(results, key=lambda x: x["updated"], reverse=True)
