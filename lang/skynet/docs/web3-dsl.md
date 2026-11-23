# Web3 Dsl

<!-- drafted by the CIOS dev queue (job #296, model tier mid); needs human review -->
## [SC W04][tiny-ok] Skynet: design a small DSL for contracts, events, storage and access control

This section outlines a lightweight Domain Specific Language for smart contract development within the Skynet framework. The DSL focuses on defining contract state, event emissions, and strict access control mechanisms. It is implemented as a pure Python module under `lang/skynet/skynet/web3/`, utilizing only the standard library. The design ensures that no live deployment occurs; all operations are restricted to testnets such as Sepolia or Bitcoin testnet. Security protocols mandate that ephemeral test keys are created with `chmod 600` permissions and are never committed to version control. Real wallets, private keys, and financial automation are strictly prohibited without explicit approval from Ariel. The grammar sketch defines core constructs for storage variables, event declarations, and role-based access modifiers. This approach keeps the Reptilian work isolated on the Drive 1.6.2 tree, preventing unauthorized imports into the main repository. The DSL parser and evaluator extend the existing Skynet infrastructure, specifically leveraging `lexer.py` and `parser.py` patterns. A corresponding pytest suite under `lang/skynet/tests/` validates the DSL syntax and semantic rules. This design prioritizes safety and reproducibility, ensuring that contract logic is verified in a sandboxed environment before any potential integration. The module remains self-contained, avoiding external dependencies to maintain portability and security. All paths are space-free to ensure compatibility with the CIOS kernel file system constraints. This documentation serves as a reference for developers working on the Skynet language extension, emphasizing the critical importance of adhering to the established security and operational guidelines.

## Solidity emitters

The plain template emitter `skynet.web3.sol_emit` was retired: it emitted
`// TODO: implement` as the body of every generated function, so its output
was never a working contract. The only Solidity emitter is now
`skynet.web3.sol_emit_aigen`, which generates real function bodies through
the ai.gen loop and rejects any output containing placeholders
(`GenerationError`). Do not reintroduce a stub emitter; see
`tests/test_web3_sol_emit_retired.py`.
