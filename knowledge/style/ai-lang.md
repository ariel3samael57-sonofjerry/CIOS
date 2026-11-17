# AI lang style and idioms

- Prototype parser + TypeScript transpiler (`aic`). Build with `npm run build` (tsc); test with `npm test`.
- Keep the grammar in `grammar.ebnf` and the compiler in `src/`. Tests live in `tests/`.
- New formatter, linter, or LSP should live in this tree and be tested with the existing smoke test.
- When emitting Solidity or other contracts, compile only for a local or testnet target; never mainnet, never wallets.
