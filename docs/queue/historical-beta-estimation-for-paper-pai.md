# Historical Beta Estimation For Paper Pai

<!-- drafted by the CIOS dev queue (job #15476, model tier large); merged on green CI, reported -->
## Historical beta estimation for paper pairs

This paper-only study computes beta values for asset pairs drawn from historical test datasets. All processing occurs inside simulated environments with no connection to external accounts or execution layers. The workflow invokes cios-model through an explicit fallback chain that begins with gemini, proceeds to groq, then openrouter, and ends with a local instance when prior options are unavailable. Core regression logic is placed directly in the target module so that tests fail before the change and succeed after it. Evidence consists of captured test output plus the exact modification record that satisfies host gate checks and full CI passage. The study limits itself to additive documentation updates that preserve existing kernel sources. Beta estimates support downstream paper risk calculations without introducing new runtime paths or data stores. Results remain reproducible across repeated testnet sessions and respect load constraints on the reference hardware.
