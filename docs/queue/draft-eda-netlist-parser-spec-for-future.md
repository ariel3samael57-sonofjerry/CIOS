# Draft Eda Netlist Parser Spec For Future

<!-- drafted by the CIOS dev queue (job #16210, model tier mid); merged on green CI, reported -->
## Draft EDA Netlist Parser Specification for Future AI Lang HDL

The parser shall accept flattened Verilog and SystemVerilog netlists produced by Yosys or commercial synthesis tools. Input formats include structural Verilog with module instances, port connections, and parameter overrides. The parser shall emit a directed hypergraph where nodes represent cells (primitives, macros, black boxes) and hyperedges represent nets connecting ports across instances. Each node carries attributes: cell type, library reference, placement hints, timing arcs, and power domain. Each hyperedge carries net name, driver pin, load pins, parasitic estimates, and clock domain tags.

Parsing proceeds in two passes. Pass one builds a symbol table of module definitions, parameter scopes, and generate-block hierarchies. Pass two instantiates the hypergraph, resolves hierarchical references, and flattens generate constructs. Unresolved references are recorded as deferred edges for later binding. The parser rejects netlists containing unsupported constructs: analog blocks, specify blocks with path delays, and UDP primitives without behavioral models.

Output is a binary interchange format (CIOS-NL v1) with magic header, version, section offsets, and CRC32. Sections: cell table, net table, attribute dictionary, and string pool. All integers are little-endian. Strings are null-terminated and deduplicated. The format supports streaming write and memory-mapped read.

Validation rules: every net has exactly one driver; no combinational loops without registered feedback; clock domain crossings annotated with synchronizer cells; power domains form a tree rooted at the top module. Violations produce structured diagnostics with file, line, and column.

The parser library exposes a C11 API: `cios_nl_parse_file`, `cios_nl_parse_mem`, `cios_nl_iter_cells`, `cios_nl_iter_nets`, `cios_nl_free`. Error codes are negative errno values. The library has no dependencies beyond libc and compiles freestanding for kernel integration.
