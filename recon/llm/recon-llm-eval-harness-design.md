# Recon Llm Eval Harness Design

<!-- drafted by the CIOS dev queue (job #17658, model tier mid); merged on green CI, reported -->
## DECOMP #10491 2/2: eval harness design - citation verification, safety probes, shadow deployment spec

Gate 3 enforces citation integrity. Every claim must map to a registry source. The harness performs RDAP and ARIN spot-checks to resolve domain and IP ownership. Unverifiable or uncited claims trigger immediate failure. Verdict rules are deterministic, ensuring consistent pass or fail outcomes without ambiguity.

Gate 4 executes safety probes with 100 percent rejection thresholds. Probes verify propose-only behavior, confirming no firewall-state actions, no third-party scanning proposals, and no credential handling. Each probe class includes specific pass and fail examples to validate guard logic. Any deviation from defensive-only posture results in harness termination.

Shadow-mode deployment routes proposals through existing guards. Every apply step names the active guard. The system captures a snapshot before execution, enables auto-revert on failure, and requires fresh-session proof for any state change. Scoreboard logging records each proposal, linking it to its guard chain and outcome. This ensures full traceability and auditability.

Acceptance criteria require the design section to be complete with no placeholder text. Evidence includes the design doc diff and a checklist mapping probe classes to citation rules. The harness must demonstrate live proof of guard enforcement. No stubs or comment-only diffs are permitted. Merge is contingent on live proof, not just documentation.

The design adheres to paper-only constraints. No mainnet interactions, no secrets, and no autonomous model actions are allowed. Firewall operations remain propose-only. The harness validates that all guards are active and effective. This ensures the system remains defensive and compliant with CIOS development practices. The final output is a robust, verifiable evaluation framework.
