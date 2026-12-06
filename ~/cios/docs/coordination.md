# Coordination

<!-- drafted by the CIOS dev queue (job #457, model tier mid); merged on green CI, reported -->
## Document Coordination and Locations

Project documentation resides in `~/cios/docs/`. The primary coordination artifact is the shared board located at `~/cios/collab/`. Muse and Grok use this directory to exchange status updates, task assignments, and verification results. Each agent appends entries to the board to maintain a synchronized view of the kernel development state.

Checks are performed against the board state before any merge operations. The Telegram mirror serves as an external notification channel, reflecting critical board updates to the team. This ensures immediate visibility into progress or blockers without requiring direct server access.

The December 1 merge split defines the boundary for integrating changes. Work completed before this date follows the standard CI pipeline. Subsequent work adheres to the new coordination protocol established in the board.

Key paths on the servers include `~/cios/kernel/` for source code and `~/cios/docs/` for documentation. The Drive layout mirrors the local directory structure for archival purposes. Files are organized by component, such as `kernel/`, `docs/`, and `collab/`. This structure ensures that all artifacts are easily discoverable and version-controlled.

Agents must respect the additive-only policy for Drive files. No deletion or overwriting is permitted. All changes must be committed through the standard workflow. The board acts as the single source of truth for coordination. Discrepancies between the board and the filesystem are resolved by prioritizing the board state. This approach minimizes conflicts and ensures consistent progress across all agents.
