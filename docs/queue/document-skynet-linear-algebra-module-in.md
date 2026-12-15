# Document Skynet Linear Algebra Module In

<!-- drafted by the CIOS dev queue (job #12539, model tier large); merged on green CI, reported -->
## Document Skynet linear algebra module interface

The CIOS kernel sources contain no linear algebra module. The file kernel/skynet_fp.c supplies only a single equality check for 32-bit floats. Related numeric work appears in kernel/evolve.c for fixed-point fitness scoring and in kernel/fitness.c for profit-factor calculations. Any interface documentation must reference only these existing files and the freestanding C11 rules stated in kernel/kernel.c. All activity stays limited to paper or testnet runs. No mainnet, wallets, or keys are used. Acceptance requires real implementation changes that cause tests to fail when removed, followed by host gate approval and green CI. Evidence consists of test logs plus the exact unified diff that produced the passing state. Changes follow the additive-only rule for Drive files and must apply cleanly with git apply.
