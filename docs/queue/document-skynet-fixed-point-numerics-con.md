# Document Skynet Fixed Point Numerics Con

<!-- drafted by the CIOS dev queue (job #7199, model tier large); merged on green CI, reported -->
## Document Skynet fixed-point numerics contract

Skynet fixed-point numerics provide deterministic arithmetic for fitness and evolution logic inside the CIOS kernel. The contract requires all calculations to stay in integer milli-units or scaled integers. evolve.c implements the base formula as fixed-point multiplication by the constant term derived from turnover. skynet_fp.c supplies the single equality predicate used to compare results without introducing rounding variance. All other modules that consume fitness values must call this predicate rather than direct comparison. The design targets paper and testnet execution only. No mainnet addresses, live orders, or external keys appear in any path. Changes must pass host gate checks and the existing test vectors before merge. Evidence consists of the applied diff plus output from the test run that exercises the equality path. The contract keeps numeric behavior identical across x86-64, aarch64, and riscv64 builds.
