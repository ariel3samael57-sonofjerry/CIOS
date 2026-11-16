# Smart Contract Budget

<!-- drafted by the CIOS dev queue (job #243, model tier mid); needs human review -->
## [SC W01][tiny-ok] Shared: RAM and disk budget for solc and a local EVM on t3.micro

The t3.micro target has 913 MB RAM, 1 GB swap, and 30 GB disk. Treat these as hard shared limits. Run one compiler or EVM process at a time; do not run solc-js and anvil concurrently. Keep compiler caches, temporary artifacts, and local chain data within the 30 GB disk budget, and prune local EVM state before it grows. Watch memory pressure because swap is limited.

Recommendation: use solc-js for compilation and anvil for a local EVM. solc-js is the lightest fit for occasional contract compilation. anvil is the preferred local EVM for short-lived tests because it starts quickly and is easy to reset. py-evm is a fallback only; its Python runtime and dependencies add memory pressure on this host. Do not leave anvil running when compiling, and stop it after tests.

All work is testnet-only: Sepolia and Bitcoin testnet. Never touch real wallets, wallet backups, or private keys. No mainnet sends. Nothing financial is automated without Ariel. Ephemeral test keys must be chmod 600 and never committed. Faucet funding is manual; ask Ariel. Reptilian work stays on the Drive 1.6.2 tree on this server; do not import Reptilian 1.2 or 1.6.2 into repo v1.0 without Ariel.
