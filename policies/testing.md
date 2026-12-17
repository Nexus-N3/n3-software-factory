# Local validation

Match validation to the significance and risks of the change. Use meaningful, reproducible tests and prefer the project's maintained test infrastructure. Justify new mechanisms where the existing approach falls short. Preserve the strength of existing validation and the required behaviour when fixing failures. Where the intended outcome depends on integrated functionality, verify it through its intended execution path as well as running focused checks where useful.

Ordinary local investigation, troubleshooting, test adjustment and reruns fall within the invocation's role and permissions. Respect Manager exclusions and direct caches and transient outputs to scratch. Preserve unrelated owner work. External services, package downloads, hardware and deployed systems require separate authority.

Report actual commands, working directories, expected and observed results, skips and limitations. Independently verify important behaviour where practical. Assess whether the proposed committed tree can reproduce the result with documented prerequisites. Simulation runs no specialist commands.

Maintained validation commands must work across specialist invocations and ordinary human execution. Never persist invocation-specific scratch paths in project commands or dependencies. The Factory configures TMPDIR and its execution environment; use ordinary project-native testing and temporary-file mechanisms. Preserve suitable established tests. Resolve execution environment problems in the Factory environment rather than adding Factory-specific code, scratch validation, configuration or test infrastructure to the target project. Transient outputs must still respect the authorized scratch boundary.
