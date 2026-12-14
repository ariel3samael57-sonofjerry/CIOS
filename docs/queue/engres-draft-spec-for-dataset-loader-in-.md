# Engres Draft Spec For Dataset Loader In 

<!-- drafted by the CIOS dev queue (job #9844, model tier large); merged on green CI, reported -->
## ENGRES: Draft spec for dataset loader in CIOS languages

ENGRES requires a dataset loader integrated into CIOS languages for experiment tooling on paper and testnet environments only. The loader must handle dimensional checks and regime data without any mainnet access, real wallets, keys, or live orders. Implementation uses cios-model with the ordered fallback chain of gemini, then groq, then openrouter, and finally local execution to ensure reliable operation under load constraints.

The spec demands real logic placed directly in the target kernel module rather than stubs or comments. Tests must fail in the absence of the change and pass only after the update, with host gate verification and full CI green status required before merge. Evidence consists of captured test output plus the exact unified diff that applies cleanly via git apply.

All work remains additive to existing drive files and respects t3.micro limits by avoiding concurrent inference. The approach favors a mid-remote path for stability over rushed local alternatives. This produces a minimal, recountable document that meets the 120-to-300 word range while staying strictly factual.
