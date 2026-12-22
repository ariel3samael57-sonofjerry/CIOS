# Draft Dataset Loader Contract For Experi

<!-- drafted by the CIOS dev queue (job #12826, model tier mid); merged on green CI, reported -->
## Draft dataset loader contract for experiment tooling

This document outlines the requirements for integrating a dataset loader into the CIOS operating system kernel. The integration is designed for use in research and testing environments, ensuring that all operations occur on testnets or simulated data, adhering strictly to security protocols. The dataset loader contract specifies the interaction between the CIOS kernel and external models via a fallback chain, prioritizing Gemini, Groq, OpenRouter, and falling back to local execution if necessary. Each model in the chain must provide usable tensors or structured records; otherwise, the process is rejected immediately.

For acceptance, the implementation must contain concrete logic within the target module, avoiding comment-only changes, scaffolding, or stub functions. Before submission, existing tests must fail, and post-submission, they must pass. Both host gate checks and full CI must report green. The evidence required includes the exact diff that produces the passing state, along with captured test output. This ensures that the implementation meets the specified criteria and enhances the reliability of AI language experiments conducted within the CIOS environment.
