# Draft Eda Netlist Parser Design For Futu

<!-- drafted by the CIOS dev queue (job #14323, model tier mid); merged on green CI, reported -->
## Draft EDA netlist parser design for future SEAL extension language roadmap item

The parser will consume flattened netlists in Verilog and Spice formats and emit a typed intermediate representation suitable for SEAL synthesis passes. Input handling uses a streaming lexer that classifies tokens into module ports, instances, nets, and parameters without loading the full design into memory. The lexer operates on a fixed-size ring buffer to bound RAM usage on the target platform.

Parsing proceeds in two phases. Phase one builds a symbol table mapping hierarchical names to type-annotated nodes. Phase two resolves cross-references and checks connectivity rules such as port direction compatibility and net fanout limits. Errors are reported with file, line, and column coordinates and collected in a bounded error list so the parser can continue and report multiple issues per run.

The intermediate representation uses arena-allocated structs with explicit lifetime management. Each node carries a kind tag, a pointer to its first child, a sibling pointer, and a payload union holding either a constant value, a parameter reference, or an instance handle. This layout avoids recursive descent on the host stack and enables iterative traversal for later passes.

A validation pass walks the IR to enforce design rules: no combinational loops, no unconnected inputs, and parameter ranges within target process limits. The pass emits a summary report including cell counts, net counts, and estimated resource usage.

The parser integrates with the existing CIOS build system as a standalone tool invoked from the SEAL toolchain. It accepts a netlist path and an optional technology library path and writes the IR to a binary file or standard output. Unit tests cover lexer tokenization, parser symbol resolution, and IR validation against a suite of golden netlists. CI runs the test suite on every change and fails if any test regresses.
