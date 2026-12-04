# Tutorial

<!-- drafted by the CIOS dev queue (job #437, model tier mid); merged on green CI, reported -->
## Borg tutorial

This tutorial targets CIOS 0.99.0 and the Borg documentation under contrib/borg/docs. Work on paper or testnet only. Keep changes additive and do not commit secrets or keys.

Install: use the allowlisted CIOS toolchain installer, confirm the compiler and test runner are present, and run the existing end-to-end checks before changing anything. If a dependency is missing, classify it as toolchain-missing and install only from the allowlist. Do not weaken tests to hide failures.

Hello world: build the smallest Borg example, run it under the CIOS test harness, and confirm the expected output. Keep the example short and match existing style. If the patch or document fails validation, regenerate it rather than rewriting unrelated files.

First IoT device: register one simulated device, verify its event path through the kernel interfaces described in kernel/, and record the observed result. Use only testnet or paper configuration; no real wallets, live orders, or mainnet access.

First Tangle publish: publish a test message from the simulated device, confirm the publish path completes, and check the result with the existing end-to-end test. Treat a timeout as a signal to fail over to the next configured remote, not to extend a single call. Merge only when CI is green.
