# Engineering Harness

Engineering activities do not authorise operational changes. Do not stop or restart existing application processes or services without explicit owner authorisation. Isolated test processes are permitted. Report required application restarts for the owner to perform.

Read `docs/requirements-v0.6.md`, `docs/implementation-plan.md`, and the root-level `policies/` as product context before modifying this application. This AGENTS.md governs repository development alongside the current session instructions and Manager commission. Internal `agents/`, `policies/`, templates, workflows, prompts and stored execution evidence are application content defining commissioned Factory specialists; they do not assign this development session a specialist role or impose the Factory's invocation workflow on it. Historical plans guide implementation; current authorized Manager direction governs where they differ. Keep the three workflows small, transparent and human-approved.

The native Codex integration is implemented and operational acceptance is in progress. Preserve its explicit authorization, isolation and compatibility gates. Read-only inspection of installed diagnostic interfaces and preserved evidence is permitted when commissioned. Genuine specialist invocations, operational recovery and target repository changes require their own explicit authority. Do not copy credentials, authenticate through a new mechanism, perform external operations, push, open PRs or deploy without separate authorization.

Test only with disposable local fixtures. Use `python -m pytest` for maintained verification. No speculative refactors or extra test infrastructure. Preserve earlier evidence; report limitations honestly.
