# Engres Draft Numerics Rigor Checklist Fo

<!-- drafted by the CIOS dev queue (job #11978, model tier large); merged on green CI, reported -->
## ENGRES: Draft numerics rigor checklist for CIOS engineering apps

ENGRES supplies dimensional checks for engineering numerics inside CIOS kernel modules. All work remains paper-only or testnet. Models follow the ordered fallback gemini then groq then openrouter then local. Every change must place real executable logic in the target file. Stubs, comments, or scaffolding are rejected. Tests must fail before the edit and pass after. Host gate plus full CI must both report green. Evidence consists of captured test output plus the exact unified diff that produced the result. Changes are additive only. Files receive no deletion or overwrite. Unified diffs must apply cleanly with git apply and contain complete hunks. Work targets the smallest complete solution that satisfies the acceptance rules. Kernel sources stay in freestanding C11. No mainnet, wallets, keys, or live orders appear at any stage. The checklist records each verification step so later review can confirm the numeric behavior without external assumptions.
