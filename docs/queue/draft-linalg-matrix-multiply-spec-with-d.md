# Draft Linalg Matrix Multiply Spec With D

<!-- drafted by the CIOS dev queue (job #13633, model tier large); merged on green CI, reported -->
## Draft linalg matrix multiply spec with dimension checks for Skynet

This document defines a matrix multiply routine with explicit dimension validation for use inside Skynet simulation steps. The routine accepts two input matrices and produces an output matrix only after confirming compatible row and column counts. All operations remain confined to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

Implementation relies on cios-model with the ordered fallback chain of gemini, followed by groq, then openrouter, and finally a local instance. Dimension checks occur before any arithmetic to prevent invalid memory access during stepping. The routine records matrix shapes, performs the multiplication when valid, and returns an error code otherwise.

Acceptance requires real logic present in the target file rather than stubs or comments. Tests must fail in the absence of the change and pass once applied. Host gate verification plus green CI results supply the required evidence through captured test output and the corresponding unified diff. The specification stays additive and avoids any overwrite of existing drive content.
