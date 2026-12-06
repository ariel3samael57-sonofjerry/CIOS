# Draft Seal Language Server Protocol Lsp 

<!-- drafted by the CIOS dev queue (job #622, model tier mid); merged on green CI, reported -->
## Draft SEAL Language Server Protocol (LSP) Specification

The SEAL Language Server Protocol (LSP) is designed to provide language-specific features such as hover information and diagnostics for the SEAL 3.5 programming language. This protocol operates over JSON-RPC and supports paper trading environments.

### JSON-RPC Methods

#### `textDocument/hover`
- **Description**: Provides hover information for a given position in the text document.
- **Parameters**:
  - `textDocument`: A TextDocumentIdentifier object.
  - `position`: A Position object indicating the location of interest.
- **Returns**: A Hover object containing the hover information.

#### `textDocument/diagnostics`
- **Description**: Retrieves diagnostics for a specific text document.
- **Parameters**:
  - `textDocument`: A TextDocumentIdentifier object.
- **Returns**: An array of Diagnostic objects representing errors, warnings, and other issues in the document.

### Fallback Chain

For resolving dependencies and fetching resources, the LSP uses a fallback chain:

1. **cios-model**
2. **fallback chain gemini**
3. **groq**
4. **openrouter**
5. **local**

This ensures that the system can access necessary resources even if the primary service is unavailable.

### Paper Trading Only

All interactions through the LSP are limited to paper trading environments. Real transactions, wallet operations, or any form of live interaction are strictly prohibited until further notice.

This draft specification outlines the basic structure and functionality of the SEAL LSP, ensuring a robust environment for developing and testing SEAL applications in a controlled manner.
