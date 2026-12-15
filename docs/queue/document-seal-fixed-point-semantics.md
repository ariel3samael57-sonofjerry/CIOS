# Document Seal Fixed Point Semantics

<!-- drafted by the CIOS dev queue (job #11881, model tier large); merged on green CI, reported -->
## SEAL Fixed Point Semantics

The kernel provides fixed point support via the skynet_fp module for paper only calculations. Equality testing for float32 values occurs through direct comparison in skynet_fp_eq_f32. This primitive feeds into evolve fitness logic that scales a base value by one minus zero point zero five times turnover then converts the result to milli units. All code stays within freestanding C11 constraints on the listed architectures. No hardware floating point extensions receive special handling beyond standard compiler behavior. Acceptance requires the logic to reside in the target source rather than comments or placeholders. Tests must demonstrate failure before the update and pass after it. Host gate review plus green CI form the merge condition. Evidence takes the form of captured test output paired with the exact diff that produced the passing state. The implementation remains restricted to testnet and paper scenarios.
