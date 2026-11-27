# Solidity Test Harness

<!-- drafted by the CIOS dev queue (job #576, model tier mid); merged on green CI, reported -->
## AI lang: Document local Solidity test harness usage

The AIlang Solidity test harness runs Solidity contracts against a local or testnet EVM without touching any public chain. First, install the required tools from the CIOS toolchain: `solc` (the Solidity compiler) and `evm` (the Ethereum VM emulator). Both packages are available via `~/cios/bin/cios-toolchain` and are verified with checksums, so no external curl|bash is needed.

Compile your contract with `solc --optimize --bin --abi <source>.sol`. The output files `<source>.bin` and `<source>.abi` are placed in the `build/` directory. Next, start the local EVM using `evm --dev --port 8545`. The `--dev` flag creates an in-memory chain that resets on each run, ensuring no persistent state leaks to a public network.

To execute a test, invoke the harness script `ai-lang-test.sh` with the contract name and the test JSON file: `./ai-lang-test.sh MyContract test_vectors.json`. The script loads the compiled bytecode, deploys it to the in-memory EVM, and runs each vector, comparing the actual output with the expected result from the JSON file. All results are printed to stdout and a summary is written to `test-report.txt`.

When you need a persistent testnet environment, replace `--dev` with `--network testnet` and point `evm` at a known testnet RPC endpoint (e.g., Sepolia). Ensure the RPC URL is stored in a local config file that is never committed; the harness reads it at runtime. This workflow keeps all testing isolated from mainnet, uses only allowed CIOS tools, and respects the no-secret policy.
