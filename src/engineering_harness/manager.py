"""Fixed Manager actions and bounded specialist proposals, not a workflow engine."""
from .storage import HarnessError

ACTION_GUIDANCE = {
    'preview': ('Preview next action', 'Review the proposed specialist work and its exact authority.', 'Approval launches one invocation only. No later stage launches automatically.'),
    'environment': ('Project environment', 'Review the installed runtime and narrowly approved resources.', 'Saving approves only the displayed resources. Verify them afterward.'),
    'diagnostics': ('Run diagnostics', 'Check configured tools inside the restricted execution boundary.', 'Version checks establish startup, not dependency completeness, application correctness or browser acceptance.'),
    'write-access': ('Verify write access', 'Verify and accept the current project boundary layout.', 'Acceptance permits a separately approved write invocation; it does not launch one.'),
    'provisioning': ('Review provisioning', 'Review the exact human-supplied repository changes.', 'Accepting retains the current stage, reviewed plan, findings and completed work.'),
    'resolve': ('Resolve clarification', 'Confirm the originating request is satisfied using current evidence.', 'Resolution returns to the same stage. Specialist continuation requires separate approval.'),
    'respond': ('Respond to clarification', 'Answer the originating question or record the requested decision.', 'The original requirements remain unchanged. Review the next invocation separately.'),
    'recover': ('Check interrupted run', 'Verify the incomplete execution before considering recovery.', 'This does not retry the specialist, accept changes or authorise repository reconciliation.'),
    'project-settings': ('Project settings', 'Review configuration belonging to this project.', 'Configuration, diagnostics and compatibility acceptance retain their separate controls.'),
    'factory-settings': ('Factory settings', 'Review installed Codex compatibility and Factory-wide defaults.', 'Each specialist still requires its own explicit invocation approval.'),
    'requirements': ('Read requirements', 'Read the original activity objective and its retained revisions.', 'Reading a document grants no authority.'),
}


def action_reference(value, available):
    """Only known, currently applicable IDs may become application controls."""
    return value if isinstance(value, str) and value in available and value in ACTION_GUIDANCE else None


def manager_request(value):
    if not isinstance(value, dict) or set(value) != {'kind', 'subject', 'instructions'}:
        raise HarnessError('Manager request requires kind, subject and instructions')
    if value['kind'] not in {'answer', 'decision', 'human-action'} or value['subject'] not in {'general', 'environment', 'dependencies'}:
        raise HarnessError('Unknown Manager request classification')
    if value['subject'] != 'general' and value['kind'] != 'human-action':
        raise HarnessError('Environment and dependency requests require human action')
    if not isinstance(value['instructions'], str) or not value['instructions'].strip() or len(value['instructions']) > 12000:
        raise HarnessError('Provide actionable instructions of at most 12,000 characters')
    return dict(value)


OPERATIONAL_HELP = '''Factory operation: the activity overview shows current stage and next action.
Project settings belongs to the project, not global Factory settings. Within an activity,
Project environment and Verify write access open the same project controls in contextual dialogs.
Saving environment resources does not run diagnostics. Run diagnostics explicitly after changes;
version checks prove tool startup only. Human installation is performed outside specialist execution.
Review provisioning accepts exact in-scope human inputs while retaining the stage and reviewed plan.
A human-action clarification stays open until explicitly resolved; acceptance may combine resolution
only when its prerequisites are satisfied and the Manager positively chooses that effect.
Project write compatibility tests a disposable replica of boundary path types, including node_modules.
A changed boundary requires fresh verification and acceptance. Compatibility acceptance does not
authorise source work. Preview next action and explicitly approve one invocation to continue.
Ask the Factory explains evidence; answers do not become Manager direction or approvals.
During execution or unsafe recovery, deterministic activity guidance remains available, but a second
specialist invocation is prohibited. Historical reports describe their original snapshots; current
readiness comes from the current-state observation. Unknown evidence must remain unknown.'''
