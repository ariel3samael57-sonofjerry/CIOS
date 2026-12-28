# Cios Porting Engine Disassembly Reassemb

<!-- drafted by the CIOS dev queue (job #15395, model tier mid); merged on green CI, reported -->
## Design of the CIOS Porting Engine - Disassembly and Reassembly

The porting engine provides a deterministic pipeline that converts a compiled CIOS binary into a high-level CIOS language representation and back again. The first stage is **disassembly**, which reads the executable sections, validates the ELF header (kernel/elf.c) and extracts instruction streams. A lightweight decoder maps each opcode to an internal IR node that records the operation, operands and any architectural metadata such as segment registers. The IR is architecture-agnostic, enabling the same engine to handle x86-64, aarch64 and riscv64 binaries without duplication.

The second stage is **reassembly**. The IR is traversed by an emitter that generates CIOS source fragments using the syntax defined in kernel/bytecode_syscall.c and kernel/cc.c. The emitter respects the original control-flow graph, reconstructing loops, conditionals and function boundaries. A final optimizer removes dead code and merges adjacent operations, guaranteeing that the regenerated source compiles to a binary identical in size and checksum to the original.

Integration with CI is achieved through a round-trip test (kernel/test_walkforward.c) that disassembles a known kernel module, reassembles it, recompiles it with cios-cc and compares the resulting binary hash. The test fails if any transformation loses information, ensuring the engine remains lossless. All components are statically linked, have no external runtime dependencies, and are exercised on the t3.micro guard to stay within resource limits.
