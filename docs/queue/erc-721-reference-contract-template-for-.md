# Erc 721 Reference Contract Template For 

<!-- drafted by the CIOS dev queue (job #982, model tier mid); merged on green CI, reported -->
## ERC-721 reference contract template for testnet verification

This document describes a minimal ERC-721 implementation that can be compiled and exercised on the local EVM test harness used by the CIOS development environment. The contract is intended solely for paper-level testing or deployment on a public testnet; it must never be used on mainnet, with real wallets, or with any private keys. All source files should reside under `contracts/erc721/` and be added to the repository without modifying existing files elsewhere in the drive.

The template includes the required interface declarations (`IERC165`, `IERC721`, `IERC721Metadata`) and a simple storage layout: a mapping from token ID to owner address, a mapping from owner to balance, and a mapping for approved operators. Constructor arguments are limited to a name and symbol, both supplied as plain strings. Minting is exposed via an internal `_mint` function that checks for zero address collisions and updates balances atomically. Transfer logic follows the ERC-721 specification, emitting `Transfer`, `Approval`, and `ApprovalForAll` events as appropriate.

Testing should be performed with the CIOS CI pipeline, ensuring that the build step succeeds and that the unit test suite (located in `tests/erc721/`) passes on the local EVM emulator. No external secrets are required; the test harness provides deterministic accounts. When the CI run completes successfully, the artifact can be uploaded to a public testnet (e.g., Sepolia) using a throw-away wallet generated on-the-fly, strictly for verification purposes. All further development must continue to respect the CIOS guidelines: no secret commits, no mainnet interaction, and all changes must be additive to the repository.
