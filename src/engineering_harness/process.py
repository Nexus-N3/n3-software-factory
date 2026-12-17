"""Declarative process definitions; fixed safety contracts cannot be overridden."""
from pathlib import Path
import yaml
from .storage import HarnessError, read_text, digest

# contract: role, authority, required output names, allowed transitions
CONTRACTS = {
    "clarification": ("operational-assistant", "read-only", ["explanation.md"], {"completed": "unchanged", "needs-clarification": "unchanged"}),
    "planning": ("planner", "read-only", ["assessment.md", "implementation-plan.md"], {"completed": "plan-review", "needs-clarification": "blocked"}),
    "plan-review": ("plan-reviewer", "read-only", ["plan-review.md"], {"ready": "implementation", "changes-required": "planning", "needs-clarification": "blocked"}),
    "implementation": ("implementer", "scoped-write", ["implementation-report.md"], {"completed": "independent-review", "incomplete": "blocked", "needs-clarification": "blocked"}),
    "independent-review": ("independent-reviewer", "read-only", ["review.md"], {"ready": "acceptance", "changes-required": "correction", "needs-clarification": "blocked"}),
    "correction": ("corrector", "scoped-write", ["corrections-report.md"], {"completed": "acceptance", "incomplete": "blocked", "needs-clarification": "blocked"}),
    "acceptance": ("acceptance-reviewer", "read-only", ["acceptance-review.md"], {"ready": "ready-to-close", "changes-required": "correction", "needs-clarification": "blocked"}),
    "draft": ("documentation-creator", "read-only", ["tutorial.md", "example.md", "guide.md"], {"completed": "doc-review", "needs-clarification": "blocked"}),
    "doc-review": ("documentation-reviewer", "read-only", ["documentation-review.md"], {"ready": "ready-to-close", "changes-required": "doc-revision", "needs-clarification": "blocked"}),
    "doc-revision": ("documentation-creator", "read-only", ["tutorial.md", "example.md", "guide.md"], {"completed": "doc-review", "needs-clarification": "blocked"}),
    "guide": ("operational-assistant", "context-only", ["guide.md"], {"completed": "human-action", "needs-clarification": "blocked"}),
    "assistance": ("operational-assistant", "context-only", ["assistance.md"], {"completed": "human-action", "needs-clarification": "blocked"}),
    "guide-review": ("documentation-reviewer", "context-only", ["guide-review.md"], {"ready": "human-action", "changes-required": "human-action", "needs-clarification": "blocked"}),
}
WORKFLOWS = {
    "engineering": ("planning", ["planning", "plan-review", "implementation", "independent-review", "correction", "acceptance"]),
    "documentation": ("draft", ["draft", "doc-review", "doc-revision"]),
    "operational-guidance": ("guide", ["guide", "assistance", "guide-review"]),
}

class StrictLoader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        if self.check_event(yaml.AliasEvent):
            raise HarnessError("YAML aliases are not allowed")
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        result = {}
        for k, v in node.value:
            key = self.construct_object(k, deep=deep)
            if not isinstance(key, str) or key == "<<" or key in result:
                raise HarnessError("Invalid, duplicate or merged YAML key")
            result[key] = self.construct_object(v, deep=deep)
        return result


def load_process(root, name):
    root = Path(root).resolve()
    if name not in WORKFLOWS:
        raise HarnessError("Unknown workflow")
    start, stages = WORKFLOWS[name]
    path = root / "workflows" / (name + ".yaml")
    try:
        raw = read_text(path, 64_000)
        definition = yaml.load(raw, Loader=StrictLoader)
    except (OSError, yaml.YAMLError, RecursionError) as exc:
        raise HarnessError(f"Invalid workflow definition: {exc}") from exc
    if not isinstance(definition, dict) or set(definition) != {"version", "id", "start", "stages"} or type(definition["version"]) is not int or definition["version"] != 1 or definition["id"] != name or definition["start"] != start:
        raise HarnessError("Invalid workflow header")
    if not isinstance(definition["stages"], dict) or set(definition["stages"]) != set(stages):
        raise HarnessError("Required stages may not be omitted or added")
    text = {"workflow": raw}
    for stage in stages:
        role, _, outputs, transitions = CONTRACTS[stage]
        cfg = definition["stages"][stage]
        # Roles and required gates are invariant; safe process variations remain declarative.
        if not isinstance(cfg, dict) or set(cfg) - {"role", "outputs", "transitions", "templates"} or cfg.get("role") != role:
            raise HarnessError(f"Stage {stage} conflicts with mandatory execution contract")
        proposed = cfg.get("outputs")
        extras = {"validation.md", "inspection.md", "limitations.md", "example.py", "revised-guide.md"}
        if (not isinstance(proposed, list) or any(not isinstance(x, str) for x in proposed)
                or len(set(proposed)) != len(proposed) or not set(outputs) <= set(proposed)
                or set(proposed) - set(outputs) - extras):
            raise HarnessError(f"Stage {stage} conflicts with mandatory output contract")
        # Source-code examples can be retained as documentation artifacts, never executed.
        if "example.py" in proposed and stage not in {"draft", "doc-revision"}:
            raise HarnessError("Example artifact is only supported in documentation stages")
        if "revised-guide.md" in proposed and stage != "assistance":
            raise HarnessError("Revised guide is only supported in assistance stages")
        actual = cfg.get("transitions")
        if not isinstance(actual, dict) or set(actual) != set(transitions):
            raise HarnessError(f"Stage {stage} conflicts with mandatory execution contract")
        for outcome, target in actual.items():
            # Owner may choose to stop on a review requiring changes rather than directly
            # proposing the next planning/correction stage. Never bypass a required gate.
            allowed = {transitions[outcome]}
            if outcome == "changes-required" and transitions[outcome] in CONTRACTS:
                allowed.add("blocked")
            if not isinstance(target, str) or target not in allowed:
                raise HarnessError(f"Stage {stage} conflicts with mandatory execution contract")
        refs = cfg.get("templates", [])
        allowed_refs = {"requirements", "implementation-plan", "implementation-report", "review-report", "corrections-report", "operational-guide", "closure-report"}
        if not isinstance(refs, list) or any(not isinstance(x, str) or x not in allowed_refs for x in refs) or len(set(refs)) != len(refs):
            raise HarnessError(f"Invalid template references in {stage}")
        text[f"agents/{role}.md"] = read_text(root / "agents" / (role + ".md"), 64_000)
    for directory, names in {"policies": ["engineering", "scope", "review", "testing", "approval", "security"],
                             "templates": ["requirements", "implementation-plan", "implementation-report", "review-report", "corrections-report", "operational-guide", "closure-report"]}.items():
        for filename in names:
            key = f"{directory}/{filename}.md"
            text[key] = read_text(root / key, 64_000)
    return {"definition": definition, "texts": text, "digest": digest(text)}
