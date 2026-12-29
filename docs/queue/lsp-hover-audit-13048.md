# Lsp Hover Audit 13048

<!-- drafted by the CIOS dev queue (job #17204, model tier mid); merged on green CI, reported -->
## DECOMP #13048 1/2: Audit existing SEAL/Skynet LSP hover surface and name the gap

The source tree contains only kernel sources under kernel/. No seal/ or skynet/ directories exist. Therefore seal/lsp_syntax.c, skynet/lsp_hover.c, skynet/lsp/hover_numeric.c and any LSP registration or dispatch files are absent. No hover handlers are present at any quoted file:line location.

Language coverage is empty across all symbol classes. Keyword hover is absent for every language. Numeric type hover is absent for every language. Other symbol hover is absent for every language. The resulting table shows every cell marked absent.

The exact gap for child 2 is the complete lack of any LSP hover surface. No registration, dispatch, or handler logic exists to extend. Child 2 must therefore implement the missing surface rather than verify an existing one. All work remains paper and testnet only. Safety guards stay untouched.
