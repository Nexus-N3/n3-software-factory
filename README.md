# N3 Software Factory | Engineering Harness

The Factory Manager commissions and reviews work. The Software Factory assesses, plans, implements and independently verifies it.

Human-led requirements. A visible engineering process. Controlled execution. Independent assurance. The factory aims to increase engineering capacity without transferring complexity to the human operator. Deliver what is required, not everything that could be improved.

## Start here

Read [Team onboarding](docs/onboarding.md) for a disposable, offline walkthrough of engineering, documentation and operational guidance. See [Architecture](docs/architecture.md), the [requirements v0.6](docs/requirements-v0.6.md), the [implementation plan v0.3](docs/implementation-plan.md), and the [implementation report](docs/implementation-report.md). The [independent review brief](docs/independent-review-brief.md) is intended for a fresh local Codex development session after installation.

```bash
# Linux, Python 3.11+, Git, PyYAML 6.x and pytest already provisioned.
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel

python -m pip install -e ".[ui]"
python -m pip install pytest httpx

harness --version
harness --help
python -m pip check

python -m pytest
```

These provisioning commands download packages from your configured package source. Use Python 3.12 (locally verified: 3.12.13), or another supported Python 3.11+ installation. The virtual environment is isolated: do not use `--system-site-packages`, which can inherit conflicting system dependencies. For offline provisioning with dependencies already installed in the isolated environment, see onboarding.

## Process and execution are separate

- `agents/`, `policies/`, `workflows/`, `templates/`: human-maintained engineering process. YAML defines supported stages, outputs and transitions; the controller enforces mandatory review and approval rules.
- `src/engineering_harness/`: Python CLI, application service, records, provider and repository boundaries.
- `docs/`: requirements, plan, architecture, onboarding and evidence.
- `examples/`: fictional briefs and a generator for a **new disposable** Git fixture.
- `tests/`: one maintained local pytest suite.
- Workspace (default `~/.local/share/n3-engineering-harness`, configurable via `HARNESS_HOME` or `--home`): project profiles, context, activities, documentation, operational guidance, reports, decisions and evidence. No private workspace ships with the source.

The local CLI is the initial interface. `harness recent` and `harness project status PROJECT` expose activity history. The optional local N3 Software Factory interface is included in 0.1.1. It uses the same workspace and controller. See [UI onboarding](docs/ui-onboarding.md) and [UI implementation report](docs/ui-implementation-report.md). The latest [UI refinement implementation and verification report](docs/reviews_and_reports/2026-12-15-ui-refinement-implementation-report.md) records controller corrections, UI changes and outstanding sandbox/browser verification.

## Registered engineering projects

Register an empty, partially prepared or existing local project directory. Add requirements and supporting documents before commissioning assessment. Each native specialist invocation requires current installed compatibility, effective policy validation and its own explicit approval. Implementation and correction also require accepted write-profile evidence for the current target layout.

After independent plan review, use **Review project preparation** to authorise Git initialisation or a development branch. Use **Try it**, **Inspect it** and **Ask the Factory** to review delivered work. Add observations and direction within the activity. Final acceptance and the local commit require separate approvals. The accepted commit excludes unrelated owner work.

Simulation exercises the workflow with synthetic data. Source edits in simulation require a registered, marked disposable fixture. Remote operations and deployment require separate authority. See [restricted native workflow](docs/onboarding.md#7-restricted-native-workflow) and [UI onboarding](docs/ui-onboarding.md).
