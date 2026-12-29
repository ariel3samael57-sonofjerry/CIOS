# Seal Specify Package Import For Linalg M

<!-- drafted by the CIOS dev queue (job #17217, model tier mid); merged on green CI, reported -->
## DECOMP #16547 1/2: Fix dangling linalg path references in SEAL import spec

Audit the existing SEAL import specification for linear algebra modules. The repository contains a valid implementation at kernel/linear_solver.c, which provides the matrix operation stubs. The current specification incorrectly references skynet/linalg.c, a path that does not exist in the source tree. This mismatch causes import failures during the build process.

Verify all module paths listed in the specification against the actual file system. Confirm that kernel/linear_solver.c is the only valid target for linear algebra operations. Remove the invalid reference to skynet/linalg.c from the import list. Do not invent new paths or create placeholder files. The fix must strictly correct the existing reference to point to the verified location.

Ensure the diff modifies only the path string within the specification file. No logic changes or new code blocks are permitted. The resulting document must remain plain ASCII without code fences. This change aligns the specification with the actual kernel source layout.

Run the host gate and CI pipeline to confirm the import resolves correctly. The build must succeed without warnings regarding missing modules. Verify that the linear solver functions are accessible through the corrected path. This step ensures the specification accurately reflects the available kernel capabilities.

Maintain all safety guards. The operation remains in paper and testnet modes only. No mainnet interactions, real wallets, or secrets are involved. The patch is minimal and focused solely on path correction. This approach prevents future import errors and maintains consistency between documentation and code.

The final output is a clean, factual update to the import specification. It removes the dangling reference and points to the existing kernel module. This resolves the build failure without introducing new complexity or risk. The change is verifiable through standard CI checks and host gate validation.
