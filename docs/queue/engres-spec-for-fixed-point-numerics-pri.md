# Engres Spec For Fixed Point Numerics Pri

<!-- drafted by the CIOS dev queue (job #8363, model tier large); merged on green CI, reported -->
## ENGRES: Spec for fixed-point numerics primitive in Skynet

The ENGRES primitive supplies fixed-point arithmetic for Skynet fitness evaluation inside evolve.c. It stores values as integers scaled by one thousand to preserve milli-unit precision during base and turnover calculations. The logic lives in kernel/engres.c and extends the existing dimensional check routine. All work remains restricted to paper or testnet settings with no mainnet activity permitted. Model access follows the fallback sequence of gemini then groq then openrouter then local cios-model. Acceptance demands complete functional code rather than stubs or comments. Tests must fail before the change and pass afterward. The host gate and CI must both report green. Evidence consists of captured test output together with the exact diff that produced the result. This approach guarantees reproducible numerics while respecting load limits and additive-only file rules.
