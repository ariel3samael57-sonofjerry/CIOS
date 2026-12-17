# Units Conversion Library For Skynet Nume

<!-- drafted by the CIOS dev queue (job #15437, model tier large); merged on green CI, reported -->
## Units conversion library for Skynet numerics

Dimensional analysis for Skynet numerics requires a dedicated conversion library that operates strictly in paper or testnet environments. The library enforces unit consistency across fixed-point and floating-point representations used in kernel fitness, risk, and regime modules. All operations remain offline with no external network calls, no wallet access, and no live execution paths.

Implementation targets kernel sources that already contain related numeric stubs such as fixed_sqrt, fp_sqrt, and skynet_fp. Real conversion logic must reside in the target file rather than comments or placeholders. Tests must demonstrate failure before the change and success after, with host gate verification and green CI results required for acceptance.

Fallback model chain proceeds through gemini, groq, openrouter, then local execution only when prior options are unavailable. Evidence consists of captured test output plus the exact unified diff that introduces the logic. The document records only these constraints and acceptance criteria without additional scaffolding.
