# Engineering Harness

Engineering activities do not authorise operational changes. Do not stop or restart existing application processes or services without explicit owner authorisation. Isolated test processes are permitted. Report required application restarts for the owner to perform.

Read `docs/requirements-v0.6.md`, `docs/implementation-plan.md`, and the root-level `policies/` before modifying this application. The engineering process is an organisational asset separate from its execution engine. Keep the three workflows small, transparent and human-approved.

This initial release is local and simulated only. Do not start real Codex, authenticate, contact remote services, execute operational guides, modify actual target repositories, push, open PRs or deploy. Do not introduce a live-provider switch until the separately authorised isolation and integration acceptance work is complete. Test only with disposable local fixtures. Use `python -m pytest` for maintained verification. No speculative refactors or extra test infrastructure. Preserve earlier evidence; report limitations honestly.
