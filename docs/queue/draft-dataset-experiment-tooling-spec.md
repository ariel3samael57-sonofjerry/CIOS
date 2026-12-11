# Draft Dataset Experiment Tooling Spec

<!-- drafted by the CIOS dev queue (job #7277, model tier large); merged on green CI, reported -->
## Draft dataset experiment tooling spec

The draft dataset experiment tooling spec defines a research kit for CIOS kernel validation on paper or testnet workloads only. All runs stay offline from mainnet activity and exclude any wallet keys or live services. The kit invokes cios-model through a strict fallback chain of gemini followed by groq then openrouter and finally a local instance. Real logic must reside inside the target file rather than stubs or comments. Tests are required to fail before the change and pass after it. Evidence consists of captured test output plus the exact unified diff that produced the result. Every accepted change must clear the host gate and full CI before merge. The spec limits scope to additive documentation updates that keep total length between one hundred twenty and three hundred words while using only plain ASCII. This approach ensures repeatable validation without introducing extraneous files or cycles.
