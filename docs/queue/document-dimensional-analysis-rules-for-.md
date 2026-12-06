# Document Dimensional Analysis Rules For 

<!-- drafted by the CIOS dev queue (job #2285, model tier large); merged on green CI, reported -->
## Document dimensional analysis rules for CIOS numerics

Dimensional analysis in CIOS ensures numeric values carry consistent units across kernel modules. All arithmetic on sizes, times, and addresses must preserve base units such as bytes, ticks, or pages. Conversion functions exist only at module boundaries and are required to document the source and target units in comments. 

Kernel code in files such as sched.c, heap.c, and pmm.c performs checks that reject mixed-dimension operations at compile time where possible. Runtime assertions verify that quantities passed to block devices or network stacks match expected dimensions. Paper and testnet builds enforce these checks; no live deployment paths are present.

Rules require explicit casts only when dimensions are proven identical. Implicit promotion between incompatible units is disallowed. Test vectors exercise boundary cases for overflow and underflow while tracking unit integrity. Documentation updates must list every numeric interface and its dimension contract. Changes follow additive review and pass all existing numeric tests before merge.
