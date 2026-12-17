# Owner decision — persistent repository engineering workspace

15 December 2026 · Decision CDX-ADR-001 · Architectural direction accepted by owner

The owner directs the Software Factory to coordinate the existing project-based Codex engineering workflow against the registered local working tree. The activity's result is an accepted implementation ready for a separate, explicit owner-authorised commit.

The repository, current branch, history, existing environment and approved dependencies persist through planning, implementation, review and correction. Implementation and correction receive repository-directory write authority, including source creation, modification, rename and deletion. Read-only specialists retain read-only maintained source, with scratch and local verification facilities.

The approved engineering scope remains binding through instructions, reviewed plans, selected findings, observed changes and owner decisions. It is not implemented through per-file writable mounts. Repository/Git baselines and before/after evidence support attribution and acceptance. The factory must not discard, reset, stash or automatically restore owner work.

This decision replaces per-invocation source copies, candidate extraction, synchronisation, promotion, exact-file source-write enforcement and their acceptance requirements. It does not authorise a replacement version control system or another execution framework. Native Codex controls remain the first choice for repository boundaries, read-only roles, Git metadata protection, credential isolation and command-network restrictions. Additional isolation requires a demonstrated unmet requirement.

Git inspection is permitted. Source-write approval grants no authority to stage, commit, switch branches, mutate repository metadata, push, merge, reset or deploy. Source-scope compliance is checked after execution. Filesystem permissions cannot classify every arbitrary source rewrite by its intent, including a working-tree-only restoration command. That distinction must remain explicit rather than claiming that a read-only `.git` mount prevents every destructive source action.

The initial real execution root remains exclusively `/home/mike/Desktop/apps/dev/factory-test`, with its existing fixture registration and marker. Native ChatGPT authentication, fresh specialist sessions, model/effort selection, bound approval, structured results, monitoring, evidence and explicit recovery remain required. Every invocation requires approval; closure remains an owner decision.

The [implementation plan v0.2](2026-12-15-restricted-codex-integration-implementation-plan-v0.2.md) and [B1 revision assessment](2026-12-15-restricted-codex-b1-design-revision.md) implement this direction at design level. Original plans, reports and diagnostics remain historical evidence. Approval of the revised implementation plan, implementation work and later authenticated trials are separate steps. No real provider enablement or target modification is authorised by this decision record.
