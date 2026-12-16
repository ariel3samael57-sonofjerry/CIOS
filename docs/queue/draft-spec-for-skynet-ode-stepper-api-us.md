# Draft Spec For Skynet Ode Stepper Api Us

<!-- drafted by the CIOS dev queue (job #13597, model tier large); merged on green CI, reported -->
## Draft spec for Skynet ODE stepper API used by physics examples

The Skynet ODE stepper API supports paper-only simulation stepping for physics examples inside the CIOS kernel. It provides deterministic integration steps on fixed-point state vectors without external dependencies or live execution paths. The design limits all operations to testnet or simulated environments and excludes any mainnet references, wallet access, or production keys. Implementation relies on cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution when prior options are unavailable.

The stepper accepts initial conditions, step size, and iteration count, then returns updated state and error metrics. Real logic must reside in the target file so that tests fail without the addition. Acceptance requires host gate verification, green CI results, and evidence consisting of test output plus the exact diff that produced the change. The document stays within the 120-300 word range using plain ASCII punctuation and no code fences.
