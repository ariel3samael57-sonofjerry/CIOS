# Clarify Repcon Role Vs Merge

<!-- drafted by the CIOS dev queue (job #9017, model tier mid); merged on green CI, reported -->
## Clarify Repcon role vs merge

The Repcon (Repository Consensus) component is responsible for validating proposals before they are merged into the CIOS code base. Its duties are limited to static analysis, policy enforcement, and conflict detection; it never performs the actual integration of changes. When a contributor submits a pull request, Repcon runs the full CI suite, checks that the change adheres to the kernel's coding standards, and confirms that no prohibited files (e.g., .env, secret keys) are introduced. Only after Repcon reports a clean status does the merge gate allow the change to be applied to the main branch.

Merging, on the other hand, is the final step that updates the repository. The merge gate verifies that Repcon's approval is present, that the CI pipeline is green, and that the change does not alter any protected assets. It then creates a merge commit that preserves the original history and triggers post-merge actions such as documentation generation and artifact publishing. By separating validation (Repcon) from integration (merge), CIOS ensures that every commit entering the main line has passed rigorous checks while keeping the merge process simple, deterministic, and auditable.
