# SEAL VS Code Extension (2.6)

Basic syntax highlighting for `.seal` files and diagnostics via `sealc check`.

## Setup
1. Install the extension (or symlink into `.vscode/extensions`).
2. Ensure `sealc` is on PATH (or set `seal.sealcPath`).
3. Open a `.seal` file — errors from `sealc check` appear as diagnostics.

For full LSP, run `sealc lsp` and point an LSP client at it.
