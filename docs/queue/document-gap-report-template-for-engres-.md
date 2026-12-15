# Document Gap Report Template For Engres 

<!-- drafted by the CIOS dev queue (job #11446, model tier large); merged on green CI, reported -->
## Document gap report template for ENGRES applications

This template guides creation of gap reports for ENGRES dimensional checks in the CIOS kernel. Reports remain restricted to paper or testnet environments with no mainnet activity, wallets, keys or live deployment. Authors invoke cios-model first, then fall back through gemini, groq, openrouter and local execution only when needed. Each report opens with observed behavior in kernel/engres.c, lists missing coverage in related modules such as fitness or evolve, and states required logic additions. Acceptance demands executable changes that pass host gate and CI only after tests fail without the update. Evidence consists of captured test output plus the exact diff that introduced the logic. Reports stay between 120 and 300 words, begin with a level-two heading, employ plain ASCII, and contain no fences or redundant text. Final validation confirms the patch applies cleanly and the new behavior matches the documented requirement.
