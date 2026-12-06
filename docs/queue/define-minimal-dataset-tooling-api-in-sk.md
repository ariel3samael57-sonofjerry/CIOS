# Define Minimal Dataset Tooling Api In Sk

<!-- drafted by the CIOS dev queue (job #2205, model tier large); merged on green CI, reported -->
## Define minimal dataset tooling API in Skynet

The minimal dataset tooling API supports experiment tracking and data handling for CIOS kernel development. It operates exclusively on paper or testnet environments with no connections to mainnet systems or external accounts. The design follows strict additive changes only and requires all patches to pass CI checks before merge.

Implementation begins with cios-model using the specified fallback sequence of gemini followed by groq then openrouter and finally local execution. This ordering favors reliable remote paths to reduce failure rates observed in prior local-only attempts. The API exposes only essential functions for dataset creation validation and retrieval while keeping total lines under strict limits derived from existing kernel modules such as kernel/observe.c and kernel/journal.c.

All documentation and code remain in plain text without embedded binaries or keys. Changes integrate directly into Skynet workflows and avoid any overwrite of prior files. Testing uses the single successful test_vectors pattern to confirm robustness before broader rollout. This approach minimizes token waste and ensures every element contributes directly to experiment reproducibility.
