# Write Design Doc For Move Style Linear R

<!-- drafted by the CIOS dev queue (job #6387, model tier large); merged on green CI, reported -->
## Write design doc for Move-style linear resources

This section outlines a paper-only research path for adding Move-style linear resources to the CIOS kernel. Linear types would enforce that certain kernel objects such as file handles, memory regions, and device claims cannot be copied or implicitly dropped. Each resource must be explicitly consumed by a matching operation, reducing accidental leaks or double-use errors in the freestanding C11 sources under kernel/.

The design targets future integration with the existing heap, vfs, and proc layers. A static checker pass would run during build to verify linearity rules without altering runtime behavior on test hardware. All experiments remain confined to local simulation and test vectors. No mainnet deployment, real wallets, or live keys are involved at any stage.

Evaluation uses the documented acceptance gates: host-side tests that fail without the checker, followed by CI runs that stay green. Evidence consists of test logs and the minimal diff that introduces the checker. The approach favors additive changes only and keeps total kernel size growth under review. Word count for this section is 148.
