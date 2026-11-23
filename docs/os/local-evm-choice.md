# Local Evm Choice

<!-- drafted by the CIOS dev queue (job #245, model tier mid); needs human review -->
## [SC W01][tiny-ok] Shared: compare anvil vs a lightweight in-process EVM against the 913 MB cap

Anvil is a full-featured development node that often exceeds the 913 MB memory cap when running alongside kernel build tasks. For CIOS smart contract testing, a lightweight in-process EVM is preferred to stay within strict resource limits. This approach avoids the overhead of a persistent chain daemon, which must never be left running after a job completes. The in-process model allows for immediate execution and teardown, ensuring no residual memory usage impacts the t3.micro load guard.

All testing must occur on testnets only, such as Sepolia or Bitcoin testnet. Mainnet interactions are strictly prohibited. No real wallets, wallet backups, or private keys may be touched. Automated financial actions are forbidden without explicit approval from Ariel. Faucet funding remains a manual process requiring Ariel’s intervention. Any ephemeral test keys generated during testing must be secured with chmod 600 and never committed to the repository.

Reptilian work remains isolated on the Drive 1.6.2 tree on this server. Do not import Reptilian 1.2 or 1.6.2 into repo v1.0 without Ariel’s permission. The goal is to maintain a minimal, secure, and resource-efficient testing environment. By choosing an in-process EVM, we ensure compliance with the 913 MB cap while adhering to all security and operational constraints. This strategy supports reliable CI outcomes without risking system stability or violating security protocols. Keep the focus on small, verifiable diffs and strict adherence to the defined boundaries.
