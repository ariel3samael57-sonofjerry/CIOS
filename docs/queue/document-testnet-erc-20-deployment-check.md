# Document Testnet Erc 20 Deployment Check

<!-- drafted by the CIOS dev queue (job #1531, model tier large); merged on green CI, reported -->
## Testnet ERC-20 Deployment Checklist for AI-lang Contracts

This checklist covers paper and testnet deployment of ERC-20 contracts written in AI-lang. It references the existing contract templates in the repository and follows the CIOS model fallback chain: gemini, then groq, then openrouter, then local. No mainnet activity, real wallets, keys, or secrets are involved at any step.

Verify the contract source compiles cleanly with the AI-lang compiler. Run the full test suite against a local fork or public testnet RPC. Confirm total supply, decimals, and token metadata match the specification. Check that mint, burn, transfer, and approval flows behave as expected under the test vectors.

Deploy to a testnet using a disposable account funded from a faucet. Record the transaction hash and contract address in the deployment log. Verify bytecode on the block explorer matches the compiled artifact. Execute a smoke test: transfer a small amount between two test accounts, approve a spender, and confirm event emission.

Monitor gas usage for each function against the established baseline. Document any deviations. Ensure the CI pipeline runs the integration tests on every push and fails if coverage drops below the threshold. Tag the deployment commit with the testnet name and date.

Rollback procedure: note the contract address and the previous verified version. If a critical issue appears, pause further interaction and open an incident. Do not promote the build to any environment beyond testnet without a green CI run and a signed checklist.
