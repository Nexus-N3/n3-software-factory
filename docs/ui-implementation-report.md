# N3 Software Factory — UI implementation and validation report

Version 0.1.1 | 12 December 2026 | Local simulated implementation; independent acceptance pending

## Scope and authorisation

Owner requested P6 UI implementation now, before installing and independently accepting the initial CLI on their workstation. This changes the sequencing proposed in implementation plan v0.3, not the requirements or live-execution boundary. Core v0.1.0 evidence and plan remain retained. No actual Codex invocation/authentication, production repository, remote Git activity, deployment or external operational test was performed.

## Implemented

- FastAPI/Uvicorn loopback service via `harness ui`; Jinja2 server-rendered pages, CSS and minimal local JavaScript. No database or frontend framework. UI dependencies are optional.
- Dashboard: projects, active/awaiting/running counts, pending decisions, filterable activity register and recent persisted events. Project pages: status, recorded baseline, Markdown handover, all three workflow types and history.
- Activity workspace: reports and previous revisions, Markdown rendering without raw HTML or remote links/images, text comparison, current stage, findings, feedback, revision/replan, closure, operational assistance, and accepted fixture documentation transfer. Feedback binds to the document path and digest with optional section reference; dispositions are shared with CLI. Existing demo provider acknowledges feedback without claiming real resolution.
- Explicit single-use approval preview bound to exact core request digest; one local worker; core lock and confirmation recheck. Read-only GET views use atomic persisted state and never invoke interrupted-state recovery; recovery is an explicit POST. No automatic progression. Visible failure and run outcomes. No real execution override.
- Loopback binding, exact Host/Origin checks, server-generated session capability and CSRF token, bounded URL-encoded forms, local-only assets, CSP, path validation and escaped owner/agent content. This remains a same-user local trust model, not an independently proven sandbox.
- Branding: provisional dark surfaces, purple/blue accents, typographic `<n>` mark and Nexus N3 wordmark. No external assets fetched. Exact approved website assets and typography not supplied or verified.

## Validation

Maintained command: `python -m pytest -q` from source root with optional UI/test packages available. Final run: **30 passed, 1 skipped in 8.46 seconds** (Python 3.13.5, FastAPI 0.128.2, httpx 0.28.1). Skip is the existing Bubblewrap OS-boundary probe; unavailable in this environment. Five UI tests exercise all three workflows through the in-process HTTP client, including correction and transfer, revision feedback/history, a stale and duplicate approval, controller lock contention, malicious Markdown, Host/Origin/CSRF, invalid report selector, and explicit interrupted-state recovery. No test requests external resources. No agent target tests executed by simulation.

A local loopback Uvicorn server started and returned the dashboard to a local HTTP client. A Chromium browser walkthrough was attempted, but navigation to loopback was blocked by the environment's browser administration policy (`ERR_BLOCKED_BY_ADMINISTRATOR`). No visual QA or screenshot is claimed. No attempt to circumvent the policy was made.

## Supplemental acceptance status

| Criterion | Evidence / outstanding limitation |
| --- | --- |
| UI-AC-01 | Two-project simulated tests and dashboard queries; visual/ordering usability review still required. |
| UI-AC-02 | All three workflows tested via HTTP; shared controller records verified. Owner-installed CLI/UI walkthrough pending. |
| UI-AC-03 | Bound comment, revision/replan, retained reports, text diff and disposition exercised. Actual agent response quality remains unverified. Clarifications use existing replanning/operational assistance rather than a separate generic chat agent. |
| UI-AC-04 | Single-use tickets, digest recheck, core lock and explicit recovery tested. Worker status is coarse (start/terminal history, not real streamed token progress); no live process cancellation. Actual subprocess and interruption behaviour remain pending. |
| UI-AC-05 | Representative HTTP and safe rendering tests pass; independent security review and actual OS/provider isolation outstanding. |
| UI-AC-06 | Provisional local visual design implemented. Browser rendering blocked here; owner visual review, accessibility walkthrough and approved brand assets required. |
| UI-AC-07 | UI onboarding delivered, maintained suite executed. Independent review and fresh owner installation remain pending. |

## Design decisions and limitations

No separate UI state database, generic feedback chat, task queue, browser automation dependency or additional service framework. Runtime preview tickets are bounded in-memory capabilities; a server restart invalidates them. A stage is not authorised until the core confirms its exact digest. Logs remain local. Per-stage summaries use persisted records; progress is limited to simulated run state and completion. UI uses new-document transfer only in marked disposable repositories, as the core requires. Existing core limitations remain, including deferred commit support, real Codex disabled, unverified isolation and no actual target test execution. Same-user local tampering, network/tool isolation for real agents and cancellation are not resolved by the UI. Human verification remains the single pytest command plus a small browser walkthrough. No claim of production readiness or engineering productivity improvement.

## Independent review handover

Review the complete repository against requirements v0.6, implementation plan v0.3 and both reports. In addition to the original core review brief, inspect UI/core authority reuse, approval freshness, repeat submission and lock behaviour, filesystem path handling, browser isolation and secret handling, document history/feedback, error recovery, accessibility and proportionality. Do not enable real Codex or perform live tests. Correct only approved findings. Verify the browser and exact visual identity on the owner workstation before accepting P6.
