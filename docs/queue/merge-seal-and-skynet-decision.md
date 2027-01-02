# Merge Seal And Skynet Decision

<!-- drafted by the CIOS dev queue (job #8401, model tier mid); merged on green CI, reported -->
## Merge SEAL and Skynet decision  

The SEAL language layer and the Skynet inference engine must be kept distinct to preserve the CIOS kernel's freestanding guarantee and to avoid accidental inclusion of network-bound code in the core. Research on existing language-role separations (Ariel, WASM, eBPF) shows that a clear boundary-SEAL handling only deterministic, compile-time-checked contracts, while Skynet provides optional, sandboxed post-execution analytics-minimizes attack surface and simplifies CI validation.  

**Action items**  
1. Add a `SEAL_ONLY` compile-time flag in `kernel/cc.c` that disables Skynet headers when set.  
2. Introduce a new test `test_seal_skynet_boundary.c` that compiles a minimal SEAL contract with the flag and asserts that any call to `skynet_fp_eq_f32` fails to link. The test must fail on the current tree, guaranteeing that the change is required.  
3. Provide a minimal unified diff that toggles the flag, updates the build script, and adds the test file. The diff must apply cleanly with `git apply` and leave no stray `.env` or secret data.  

The CI pipeline will run the new test on the testnet configuration only; successful execution proves the boundary is enforced. Once the CI gate is green, the merge can proceed, ensuring that SEAL remains a pure, deterministic kernel component while Skynet stays an optional, isolated service.
