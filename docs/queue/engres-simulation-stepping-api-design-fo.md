# Engres Simulation Stepping Api Design Fo

<!-- drafted by the CIOS dev queue (job #6564, model tier large); merged on green CI, reported -->
## ENGRES: Simulation stepping API design for Skynet

ENGRES supplies the dimensional check layer for simulation stepping inside Skynet. The design keeps every operation paper-only or testnet. No mainnet paths, no wallet access, and no live order execution exist in the specification. Stepping proceeds through discrete calls that advance state, apply regime filters, and record metrics without side effects on external systems.

The API centers on a single entry that accepts a simulation context, a step count, and a set of paper parameters. Each step invokes the ENGRES check before any fitness or risk calculation. Model selection follows the fixed fallback chain of gemini, groq, openrouter, and local. Real logic must reside in the target file; stubs or comment placeholders fail the acceptance gate.

Tests exercise the stepping loop directly. They must fail when the change is absent and pass only after the implementation lands. Host gate verification plus green CI complete the evidence package. The resulting document records test output and the exact diff that introduced the logic. All work stays within the documented constraints for kernel sources and simulation stubs already present in the tree.
