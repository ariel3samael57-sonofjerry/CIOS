# Draft Spec For Experiment Dataset Versio

<!-- drafted by the CIOS dev queue (job #11300, model tier large); merged on green CI, reported -->
## Draft spec for experiment dataset versioning in Skynet

This research tooling document defines a minimal process for versioning experiment datasets inside Skynet. All work remains on paper or testnet. No mainnet activity, real wallets, keys, secrets, or live orders are permitted at any stage.

Datasets receive a version identifier formed from a short hash plus a timestamp. Storage occurs through existing kernel journal and ramfs paths. Each new version records the exact input parameters, the model chain used, and the resulting metrics. The chain begins with cios-model, then falls back to gemini, groq, openrouter, and finally a local instance when prior options are unavailable.

Acceptance requires real logic inside the target file. No stubs, comment-only changes, or scaffolding are allowed. Tests must fail before the change and pass after it. A host gate check plus green CI must precede any merge. Evidence consists of captured test output together with the exact diff that produced the result.

Version files stay additive. Existing entries are never overwritten. The process favors the smallest complete description that still satisfies the acceptance rules. All steps remain inside the documented kernel sources and avoid external dependencies beyond the listed fallback chain.
