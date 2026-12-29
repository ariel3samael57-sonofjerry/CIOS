# Cios Porting Source Transpiler Any Langu

<!-- drafted by the CIOS dev queue (job #15397, model tier mid); merged on green CI, reported -->
## Design

The CIOS source transpiler is a modular pipeline that converts arbitrary source languages into the CIOS-compatible C11 subset used by the kernel. The front-end consists of a language-agnostic lexer that tokenises input based on Unicode code points and a configurable grammar selector. Each supported language provides a small descriptor file describing its token set, operator precedence and AST node mapping. The descriptor is loaded at runtime, allowing new languages to be added without recompiling the transpiler.

The lexer feeds a language-specific parser that builds a language-neutral abstract syntax tree (AST). The AST uses a minimal set of node types - literals, identifiers, binary/unary operators, control flow constructs and function definitions - sufficient to express the semantics required by the CIOS kernel. A validation pass checks for constructs that cannot be expressed in the CIOS subset (for example, dynamic memory allocation beyond the kernel heap) and reports precise diagnostics.

The back-end walks the validated AST and emits CIOS C11 code. It performs type inference, maps high-level constructs to kernel-provided primitives (e.g., converting a Python list comprehension to a loop over the kernel slab allocator) and inserts required includes such as `<cios/kernel.h>`. Optimisation passes are lightweight: constant folding, dead-code elimination and inlining of small functions to keep the generated binary within the kernel size budget.

Integration with the CI system is achieved through a dedicated test harness under `kernel/tests/transpiler`. The harness compiles the generated C code with the existing `cios-cc` compiler and runs a suite of functional tests that compare runtime behaviour against reference implementations. Failure of any test blocks the host-gate, ensuring that only fully verified transpiler changes are merged. The design emphasises extensibility, deterministic output and strict adherence to the CIOS kernel's resource constraints.
