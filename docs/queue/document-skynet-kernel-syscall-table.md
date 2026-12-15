# Document Skynet Kernel Syscall Table

<!-- drafted by the CIOS dev queue (job #11868, model tier large); merged on green CI, reported -->
## Documenting the Skynet Kernel Syscall Table

The Skynet kernel syscall table is implemented in the primary syscall module along with supporting files for journal logging and bytecode handling. These components operate under freestanding C11 constraints for x86-64, aarch64, and riscv64 targets. Related entries cover memory mapping, timer access, and event sequencing, all restricted to paper or testnet use. No mainnet references, wallet operations, or live execution paths appear in the sources. Documentation records only the existing function signatures and their file locations without introducing new logic. Acceptance depends on tests that exercise real code paths and fail in the absence of the documented entries. All material passes host gate review and CI validation before inclusion. Evidence takes the form of test output paired with the precise source adjustments. This produces a compact reference limited to verified kernel behavior.
