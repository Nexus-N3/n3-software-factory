"""Local human-facing adapter; no unattended approval flags."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import sys
import time
from . import __version__
from .workflow import load_backend
from .storage import HarnessError, digest, read_json, read_text
from .workflow import Harness, finding_status
from .presentation import duration, usage
from .documents import local_documents

KINDS = {"activity": "engineering", "docs": "documentation", "ops": "operational-guidance"}


def preview(req):
    print(f"\nProposed action: {req['stage']}")
    print(f"Repository: {req.get('repo') or '(context only)'}")
    if req["stage"] == "documentation-transfer":
        print(f"Activity: {' / '.join(req['activity'])} | Approval version: {req['approval_version']}")
        for name, rec in req['artifacts'].items():
            print(f"Accepted {name}: {rec['path']} | SHA-256: {rec['sha256']}")
        print(f"Owner acceptance: {req['acceptance']['path']} | SHA-256: {req['acceptance']['sha256']}")
        print(json.dumps(req["changes"], indent=2))
        print(f"Source snapshot: {req['snapshot']}")
        print(f"Request digest: {digest(req)}")
        return
    print(f"Requested model / reasoning: {req.get('model')} / {req.get('reasoning')} | Provenance: {req.get('selection', {}).get('provenance')}")
    print(f"Actual repository authority: {req.get('repository_authority', req['authority'])}")
    print('Reviewed local validation commands:')
    for command in req['test_commands']:
        print(f'  {command}')
    if not req['test_commands']:
        print('  None listed.')
    if req.get('allow_local_validation'):
        print('The invocation covers ordinary local verification and troubleshooting within its authority.')
    print('Validation provenance: ' + json.dumps(req.get('validation_provenance', {}), indent=2))
    print(f"Dependency reads: {req['dependency_reads']} | Limit: {req['timeout_seconds']} seconds")
    if req.get('execution'):
        print(f"Output limit: {req['execution']['output_limit_bytes']} bytes | Prompt limit: {req['execution']['prompt_limit_bytes']} bytes")
    print(f"Role: {req['role']} | Access contract: {req['authority']} | Provider: {req['backend']}")
    snap = req["snapshot"]
    if snap:
        print(f"Branch: {snap['branch']} | HEAD: {snap['head']} | snapshot: {snap['digest']}")
        print(f"Protected dirty paths: {', '.join(req['protected']) or '(none)'}")
    if req.get('question'):
        print(f"Question: {req['question']['text']}")
        print(f"Reference: {req['question'].get('document', '')} {req['question']['anchor']}".rstrip())
    else:
        print(f"Requirements revision: {req['revision']} | {req['objective'].strip()}")
    print(f"Process digest: {req['process_hash']}")
    print(f"Prior reports: {', '.join(req['prior_reports']) or '(none)'}")
    print(f"Outputs: {', '.join(req['outputs'])}")
    print(f"Approved working scope: {', '.join(req['allowed_paths'] + req.get('allowed_roots', [])) or '(none)'}")
    if req.get('adopted_paths'):
        print(f"Existing work included in the plan: {', '.join(req['adopted_paths'])}")
    for finding in req['selected']:
        print(f"Selected {finding['id']}: {finding['recommendation']} ({', '.join(finding['paths'])})")
    if req['stage'] == 'implementation':
        print("Approval commissions delivery within the accepted plan and its boundaries. Plan assurance: " + req.get("plan_review_disposition", "legacy reviewed plan"))
    print(f"Restrictions: {req['restrictions']}")
    print(f"Request digest: {req['digest']}")


def confirm(req):
    preview(req)
    if not sys.stdin.isatty():
        print("Interactive terminal required; no execution authorised.")
        return False
    try:
        return input("Type APPROVE to authorise this exact action: ").strip() == "APPROVE"
    except (EOFError, KeyboardInterrupt):
        return False


def status(root, state, harness=None):
    print(f"{state['project']} / {state['kind']} / {state.get('display_name', state['id'])} ({state['id']})")
    print(f"Stage: {state['stage']} | Status: {state['status']}")
    print(state['message'])
    if harness is not None:
        current = harness.current_activity(state['project'],state['kind'],state['id'])
        if current['next_action'] in current['actions']:
            action = current['actions'][current['next_action']]
            print(f"Next: {action['label']}. {action['why']} {action['effect']}")
        if state['status']=='running':
            print(current['execution'].get('observation',''))
            print('Source observation is deferred until execution stops and termination is established.')
            return
    print(f"Requirements revision {state['revision']} | {root / 'requirements.md'}")
    print(f"Reports ({len(state['artifacts'])} current; earlier revisions retained):")
    for name, info in sorted(state['artifacts'].items()):
        print(f"  {name}: {root / info['path']}")
    for f in state['findings']:
        print(f"  {f['id']}: {f['kind']} / {finding_status(f)} / {f['decision']} — {f['recommendation']}")
    for item in state.get('feedback', []):
        print(f"Feedback: {item.get('id', '(legacy)')} {item.get('disposition', 'open')} {item.get('document', '(activity)')} {item.get('anchor', '')} | {item['text']}")
    print(f"Runs: {len(state['runs'])}; Evidence: {root / 'evidence'}")
    if state['runs']:
        latest = state['runs'][-1]
        print(f"Latest specialist outcome: {latest['outcome']} | Duration: {duration(latest.get('seconds'))} | {usage(latest.get('usage'))}")
        if harness is not None:
            print(json.dumps(harness.progress(state['project'], state['kind'], state['id']), indent=2))
        if latest.get('changed_paths'):
            print(f"Latest changed paths: {', '.join(latest['changed_paths'])}")
            print(f"Diff: {root / 'evidence' / 'runs' / latest['id'] / 'changes.diff'}")
    if harness is not None and state['expected_snapshot'] is not None:
        recovery = harness.recovery_readiness(state['project'], state['kind'], state['id'])
        if recovery and not recovery['preview_available']:
            recorded = state.get('expected_native_snapshot') or state['expected_snapshot']
            print(f"Last recorded repository (not a current observation): branch {recorded['branch']} | HEAD {recorded['head']} | snapshot {recorded['digest']}")
            print(f"Current repository observation unavailable: {recovery['reason']}")
            return
        try:
            if harness.repo_state(harness.profile(state['project']), state['kind']) != state['expected_snapshot']:
                print("WARNING: source snapshot changed; replan/refresh before execution or acceptance.")
        except HarnessError as exc:
            print(f"Source status unavailable: {exc}")


def parser():
    p = argparse.ArgumentParser(prog="harness", description="N3 Software Factory — local engineering harness")
    p.add_argument("--version", action="version", version=__version__)
    p.add_argument("--home", default=os.environ.get("HARNESS_HOME", str(Path.home() / ".local/share/n3-engineering-harness")))
    p.add_argument("--process-root", default=os.environ.get("HARNESS_PROCESS_ROOT", str(Path(__file__).resolve().parents[2])))
    groups = p.add_subparsers(dest="group", required=True)
    prj = groups.add_parser("project").add_subparsers(dest="action", required=True)
    reg = prj.add_parser("register")
    reg.add_argument("project")
    choice = reg.add_mutually_exclusive_group(required=True)
    choice.add_argument("--repo")
    choice.add_argument("--context-only", action="store_true")
    reg.add_argument("--fixture", action="store_true", help="allow scripted changes in an explicitly marked disposable repo")
    reg.add_argument("--document", action="append", default=[], help="project document (repeatable)")
    prj.add_parser("list")
    pp = prj.add_parser("status")
    pp.add_argument("project")
    ui = groups.add_parser("ui", help="local Software Factory web interface")
    ui.add_argument("--port", type=int, default=8765)
    settings = groups.add_parser("settings", help="validated factory/specialist defaults").add_subparsers(dest="action", required=True)
    settings.add_parser("show")
    settings.add_parser("environment-status", help="project environment and retained restricted diagnostics").add_argument("--project", required=True)
    settings.add_parser("environment-diagnose", help="run approved local runtime diagnostics; no inference").add_argument("--project", required=True)
    settings.add_parser("codex-status", help="detected installed identity and local compatibility acceptance").add_argument("--project")
    settings.add_parser("codex-verify", help="run local native diagnostics without a model turn").add_argument("--project")
    codex_accept = settings.add_parser("codex-accept", help="explicitly accept a successful local compatibility assessment")
    codex_accept.add_argument("--project")
    codex_accept.add_argument("--assessment", required=True)
    codex_accept.add_argument("--reason", required=True)
    save = settings.add_parser("set")
    save.add_argument("--specialist", help="omit to modify factory defaults")
    save.add_argument("--model", help="model identifier, or inherit for a specialist")
    save.add_argument("--reasoning", help="reasoning effort, or inherit for a specialist")
    save.add_argument("--expected-revision", type=int, required=True)
    recent = groups.add_parser("recent", help="recent activity across projects")
    recent.add_argument("--limit", type=int, default=10)
    for group, kind in KINDS.items():
        sub = groups.add_parser(group).add_subparsers(dest="action", required=True, metavar="ACTION")
        actions = ["create", "seal", "status", "next", "findings", "decide", "revise", "replan", "pause", "resume", "close", "abandon", "proceed", "feedback", "feedback-status", "note", "progress", "cancel", "history", "reconcile", "confirm-stopped", "readiness", "validation", "recover"]
        if group == "docs":
            actions.append("transfer")
        if group == "ops":
            actions += ["help", "review"]
        if group == "activity":
            actions += ["ask", "direction", "owner-finding", "prepare-git", "commit", "confirm-git-state", "recover-response", "skip-plan-review", "confirm-provisioning", "resolve-clarification", "respond-clarification", "classify-clarification"]
        sub.metavar = "{" + ",".join(actions) + "}"
        for action in actions:
            cmd = sub.add_parser(action, aliases=["feedback-disposition"] if action == "feedback-status" else [])
            cmd.add_argument("project")
            cmd.add_argument("activity")
            if action == "create":
                cmd.add_argument("--name", help="human-readable activity name")
                cmd.add_argument("--objective")
                if group == "activity":
                    cmd.add_argument("--related-activity")
                    cmd.add_argument("--hygiene", action="store_true", help="commission an independent codebase hygiene review")
            if action == 'validation':
                cmd.add_argument('--commands', help='JSON array of exact reviewed commands; [] excludes all; omit to inspect')
                cmd.add_argument('--digest', help='current validation options digest')
                cmd.add_argument('--reason', default='')
                cmd.add_argument('--legacy-reviewed', action='store_true', help='owner declares these exact commands already assessed in the cited legacy plan and review')
            if action in {"create", "revise"}:
                cmd.add_argument("--requirements")
                cmd.add_argument("--document", action="append", default=[], help="activity document (repeatable)")
            if action in {"revise", "replan", "resume", "close", "abandon", "proceed"}:
                cmd.add_argument("--reason", required=True)
            if action == "progress":
                cmd.add_argument("--watch", action="store_true", help="poll locally until terminal; Ctrl+C stops monitoring")
            if action == "cancel":
                cmd.add_argument("--run", required=True, help="exact active invocation identity from progress")
            if action == "confirm-stopped":
                cmd.add_argument("--reason", required=True)
            if action in {"reconcile", "recover-response", "skip-plan-review", "confirm-provisioning", "resolve-clarification"}:
                cmd.add_argument("--preview", action="store_true")
                cmd.add_argument("--digest", help="digest of the inspected repository reconciliation preview")
                cmd.add_argument("--reason")
            if action == 'confirm-provisioning':
                cmd.add_argument('--resolve',action='store_true',help='explicitly combine resolution when prerequisites are complete')
            if action in {'respond-clarification','classify-clarification'}:
                cmd.add_argument('--version',type=int,required=True)
                cmd.add_argument('--text',required=True)
            if action == 'classify-clarification':
                cmd.add_argument('--request-kind',choices=['answer','decision','human-action'],required=True)
                cmd.add_argument('--subject',choices=['general','environment','dependencies'],required=True)
                cmd.add_argument('--reason',required=True)
            if action in {"next", "ask"}:
                cmd.add_argument("--preview", action="store_true")
                cmd.add_argument("--backend", "--provider", dest="backend", choices=["simulated", "codex"], default="codex" if action == "ask" else "simulated")
                cmd.add_argument("--model")
                cmd.add_argument("--reasoning")
                cmd.add_argument("--budget", type=int, choices=[120, 300, 600, 1200])
                cmd.add_argument("--script", help="owner-authored synthetic response JSON, never executable")
            if action == "ask":
                cmd.add_argument("--question", required=True)
                cmd.add_argument("--anchor", default="")
                cmd.add_argument("--document", help="exact requirements-history or reports path from the activity")
            if action == "direction":
                cmd.add_argument("--category", choices=["clarification", "correction", "scope", "future"], required=True)
                cmd.add_argument("--text", required=True)
                cmd.add_argument("--attachment", action="append", default=[])
            if action == "owner-finding":
                cmd.add_argument("--evidence", required=True)
                cmd.add_argument("--impact", required=True)
                cmd.add_argument("--resolution", required=True)
                cmd.add_argument("--path", action="append", default=[])
                cmd.add_argument("--severity", choices=["blocker", "risk"], default="blocker")
            if action in {"prepare-git", "commit", "confirm-git-state"}:
                cmd.add_argument("--preview", action="store_true")
                if action == "prepare-git":
                    cmd.add_argument("--keep-branch", action="store_true")
                elif action == "commit":
                    cmd.add_argument("--message", required=True)
                    cmd.add_argument("--author-name", default="")
                    cmd.add_argument("--author-email", default="")
            if action == "decide":
                cmd.add_argument("finding")
                cmd.add_argument("--decision", choices=["approve", "reject", "defer", "accept-risk"], required=True)
                cmd.add_argument("--reason", default="")
                cmd.add_argument('--addresses-blocking', action='store_true',
                                 help='Reject/defer with a rationale addressing blocking consequences within current authority')
            if action in {"feedback", "note", "help", "review"}:
                key = "--question" if action == "help" else "--text"
                options = cmd.add_mutually_exclusive_group(required=True)
                options.add_argument(key, dest="text")
                options.add_argument("--file", help="redacted text file")
            if action == "feedback-status":
                cmd.add_argument("feedback_id")
                status_options = cmd.add_mutually_exclusive_group(required=True)
                status_options.add_argument("--status", dest="disposition", help="feedback status", choices=["open", "resolved", "deferred"])
                status_options.add_argument("--disposition", dest="disposition", help=argparse.SUPPRESS, choices=["open", "resolved", "deferred"])
                cmd.add_argument("--reason", required=True)
            if action == "transfer":
                cmd.add_argument("--mapping", required=True)
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.group == "ui":
            try:
                from .web import serve
            except ImportError as exc:
                raise HarnessError("Install the optional UI dependencies; see onboarding") from exc
            serve(args.home, args.process_root, args.port)
            return 0
        h = Harness(args.home, args.process_root)
        # Monitoring/cancellation must remain available while execution holds the guard.
        if args.group in KINDS and args.action in {"progress", "cancel"}:
            key = (args.project, KINDS[args.group], args.activity)
            if args.action == "cancel":
                h.cancel(*key, expected_run=args.run)
                print("Cancellation requested; termination is not confirmed. Inspect progress and the terminal outcome.")
                return 0
            while True:
                info = h.progress(*key)
                print(json.dumps(info, indent=2), flush=True)
                if not args.watch or info['status'] not in {'running', 'starting', 'finalising'}:
                    return 0
                time.sleep(1)
        with h.guard():
            if args.group in KINDS and args.action == 'recover':
                root, state = h.recover_interrupted(args.project, KINDS[args.group], args.activity)
                status(root, state)
                return 0
            if args.group == "settings":
                if args.action.startswith('environment-'):
                    from .compatibility import environment_status
                    result = (h.environment_diagnostics(args.project) if args.action == 'environment-diagnose'
                              else environment_status(h, args.project))
                    print(json.dumps(result, indent=2))
                    return 0 if result.get('result', result.get('status')) == 'passed' else 1
                if args.action.startswith('codex-'):
                    from . import compatibility
                    from .repository import codex_repository
                    target = str(codex_repository(h.profile(args.project))) if args.project else None
                    if args.action == 'codex-status':
                        result = compatibility.status(h.home, target)
                    elif args.action == 'codex-verify':
                        result = compatibility.assess(h.home, target)
                    else:
                        current = compatibility.status(h.home, target)
                        print(json.dumps(current, indent=2))
                        if not sys.stdin.isatty() or input('Type ACCEPT to accept compatibility only, without enabling execution: ').strip() != 'ACCEPT':
                            raise HarnessError('Explicit owner compatibility acceptance required')
                        result = compatibility.accept(h.home, args.assessment, args.reason, target)
                    print(json.dumps(result, indent=2))
                    return 1 if result.get('result') in {'failed', 'incomplete'} else 0
                current = h.execution_settings()
                if args.action == "set":
                    value = current['settings']
                    layer = value['specialists'].setdefault(args.specialist, {}) if args.specialist else value['factory']
                    if args.model is None and args.reasoning is None:
                        raise HarnessError('Specify at least one setting explicitly')
                    for field in ('model', 'reasoning'):
                        choice = getattr(args, field)
                        if choice == 'inherit' and args.specialist:
                            layer.pop(field, None)
                        elif choice is not None:
                            layer[field] = choice
                    h.save_execution_settings(value['factory'], value['specialists'], args.expected_revision)
                print(json.dumps(h.execution_settings(), indent=2))
                return 0
            if args.group == "project":
                if args.action == "register":
                    print(json.dumps(h.register(args.project, args.repo, args.fixture,
                                                documents=local_documents(args.document)), indent=2))
                elif args.action == "list":
                    for p in h.list_projects():
                        print(f"{p['id']}  {p['repo'] or '(context only)'}")
                else:
                    print(json.dumps(h.profile(args.project), indent=2))
                    for s in h.list_activities(args.project):
                        print(f"{s['kind']} / {s['id']}: {s['stage']} / {s['status']}")
                return 0
            if args.group == "recent":
                records = []
                for p in h.list_projects():
                    for s in h.list_activities(p['id']):
                        for event in s['events']:
                            records.append((event['at'], p['id'], s['id'], event['action'], event.get('stage', '')))
                for event in sorted(records, reverse=True)[:max(0, args.limit)]:
                    print(" | ".join(event))
                return 0
            key = (args.project, KINDS[args.group], args.activity)
            action = args.action
            if action == 'respond-clarification':
                h.respond_to_clarification(*key,args.text,args.version)
            elif action == 'classify-clarification':
                h.classify_clarification(*key,{'kind':args.request_kind,'subject':args.subject,'instructions':args.text},args.version,args.reason)
            elif action in {'confirm-provisioning','resolve-clarification'}:
                options = {'resolve':args.resolve} if action=='confirm-provisioning' else {}
                inspect = h.provisioning_preview if action=='confirm-provisioning' else h.resolution_preview
                apply = h.confirm_provisioning if action=='confirm-provisioning' else h.resolve_clarification
                proposal = inspect(*key,**options)
                print(json.dumps(proposal,indent=2))
                if args.preview:
                    return 0
                if args.digest!=proposal['digest'] or not args.reason or not sys.stdin.isatty() or input('Type APPROVE to record this decision only: ').strip()!='APPROVE':
                    raise HarnessError('Current preview digest, rationale and explicit Manager approval required')
                apply(*key,args.digest,args.reason,**options)
            elif action == "create":
                print(h.create(*key, args.requirements, display_name=args.name, objective=args.objective,
                               documents=local_documents(args.document), related_activity=getattr(args, 'related_activity', None),
                               purpose='hygiene' if getattr(args, 'hygiene', False) else None))
            elif action == 'validation':
                if args.commands is not None:
                    h.select_validation(*key, json.loads(args.commands), args.digest, args.reason, legacy_reviewed=args.legacy_reviewed)
                print(json.dumps(h.validation_options(h.state(*key)[1]), indent=2))
                return 0
            elif action == "seal":
                h.seal(*key)
            elif action in {"next", "ask"}:
                backend = load_backend(args.backend, args.script, {k: getattr(args, k) for k in ('model', 'reasoning') if getattr(args, k) is not None})
                question = None
                if action == "ask":
                    question = {'text': args.question, 'anchor': args.anchor}
                    if args.document:
                        from .storage import safe_path, sha
                        root = h.activity_dir(*key)
                        question.update(document=args.document, revision=sha(read_text(safe_path(root, args.document)).encode()))
                if args.preview:
                    preview(h.preview(*key, backend, question=question, budget=args.budget))
                    return 0
                if args.backend == 'codex':
                    readiness = h.provider_readiness(*key, question=question is not None)
                    if not readiness['available']:
                        raise HarnessError('; '.join(readiness['reasons']))
                if not h.next(*key, backend, confirm, question=question, budget=args.budget):
                    print("Not authorised; no agent invocation.")
                    return 2
                if question is not None:
                    root, s = h.state(*key)
                    print(read_text(root / s['clarifications'][-1]['answer']))
                    return 0
            elif action in {"prepare-git", "commit", "confirm-git-state"}:
                options = {'keep_branch': getattr(args, 'keep_branch', False), 'message': getattr(args, 'message', ''),
                           'author_name': getattr(args, 'author_name', ''), 'author_email': getattr(args, 'author_email', '')}
                proposal = h.git_preview(*key, action, **options)
                print(json.dumps({k: v for k, v in proposal.items() if k != 'repository'}, indent=2))
                if args.preview:
                    return 0
                if not sys.stdin.isatty() or input('Type APPROVE to authorise this Git operation: ').strip() != 'APPROVE':
                    return 2
                h.git_action(*key, action, proposal['digest'], **options)
            elif action == "direction":
                h.add_direction(*key, args.category, args.text, documents=local_documents(args.attachment))
            elif action == "owner-finding":
                h.owner_finding(*key, args.evidence, args.impact, args.resolution, args.path, args.severity)
            elif action == "readiness":
                print(json.dumps(h.provider_readiness(*key), indent=2))
                return 0
            elif action == "history":
                print(json.dumps(h.invocation_history(*key), indent=2))
                return 0
            elif action == "confirm-stopped":
                recovery = h.recovery_readiness(*key)
                if not recovery or not recovery.get('stop_required'):
                    raise HarnessError('No unknown-termination confirmation available; inspect recovery state')
                print(json.dumps(recovery, indent=2))
                if not sys.stdin.isatty() or input('Type STOPPED to state all invocation processes stopped: ').strip() != 'STOPPED':
                    raise HarnessError('Explicit owner process-stop statement required')
                h.confirm_processes_stopped(*key, args.reason, expected_run=recovery['run'], expected_execution_digest=recovery['execution_digest'])
            elif action == "reconcile":
                req = h.reconciliation_preview(*key)
                print(json.dumps(req, indent=2))
                if args.preview:
                    return 0
                if not args.digest or args.digest != req['digest']:
                    raise HarnessError('Supply the digest of the current inspected reconciliation preview')
                if not args.reason or not sys.stdin.isatty() or input('Type APPROVE to confirm the repository state and resume planning: ').strip() != 'APPROVE':
                    raise HarnessError('Explicit repository state confirmation and owner reason required')
                h.reconcile(*key, args.digest, args.reason)
            elif action in {'recover-response', 'skip-plan-review'}:
                inspect = h.response_recovery_preview if action == 'recover-response' else h.plan_bypass_preview
                apply = h.recover_response if action == 'recover-response' else h.bypass_plan_review
                req = inspect(*key)
                print(json.dumps(req, indent=2))
                if args.preview:
                    return 0
                if not args.digest or args.digest != req['digest']:
                    raise HarnessError('Supply the digest of the current inspected decision preview')
                if not args.reason or not sys.stdin.isatty() or input('Type APPROVE to authorize this recorded decision only: ').strip() != 'APPROVE':
                    raise HarnessError('Explicit Manager approval and rationale required')
                apply(*key, args.digest, args.reason)
            elif action == "decide":
                h.decide(*key, args.finding, args.decision, args.reason, addresses_blocking=args.addresses_blocking)
            elif action == "revise":
                if not args.requirements and not args.document:
                    raise HarnessError('Supply revised requirements or a replacement document')
                h.replan(*key, args.reason, args.requirements, documents=local_documents(args.document))
            elif action == "replan":
                h.replan(*key, args.reason)
            elif action == "pause":
                h.pause(*key)
            elif action == "resume":
                h.resume(*key, args.reason)
            elif action == "proceed":
                h.proceed(*key, args.reason)
            elif action in {"close", "abandon"}:
                h.close(*key, args.reason, abandon=action == "abandon")
            elif action in {"feedback", "note", "help", "review"}:
                text = read_text(Path(args.file)) if args.file else args.text
                if action == "feedback":
                    h.feedback(*key, text)
                else:
                    print("Only supply redacted observations; never include private keys, passwords or tokens.")
                    h.note(*key, text, question=action == "help", review=action == "review")
            elif action in {"feedback-status", "feedback-disposition"}:
                h.feedback_disposition(*key, args.feedback_id, args.disposition, args.reason)
            elif action == "transfer":
                if not h.transfer(args.project, args.activity, read_json(Path(args.mapping)), confirm):
                    print("Transfer not authorised")
                    return 2
            elif action == "findings":
                _, s = h.state(*key)
                print(json.dumps([{**f, 'status': finding_status(f)} for f in s['findings']], indent=2))
                return 0
            root, s = h.state(*key)
            status(root, s, h if action == "status" else None)
            if action == "next":
                print(json.dumps(h.progress(*key), indent=2))
            return 0
    except (HarnessError, OSError, ValueError) as exc:
        print(f"Blocked: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Interrupted; no automatic retry.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
