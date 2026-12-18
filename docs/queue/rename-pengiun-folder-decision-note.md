# Rename Pengiun Folder Decision Note

<!-- drafted by the CIOS dev queue (job #6371, model tier large); merged on green CI, reported -->
## Rename Pengiun folder decision note

The decision to rename the Pengiun folder follows established CIOS naming rules for all kernel and documentation components. Work stays restricted to paper and testnet settings with no mainnet activity, real wallets, keys, secrets or live orders permitted. The cios-model handles the task through its fallback chain of gemini then groq then openrouter and local execution last. Acceptance depends on real logic placed in the target file rather than stubs or comment scaffolding. Tests must fail without the change. Host gate verification plus full CI must both report green. Evidence takes the form of captured test output and the exact diff that records the modification. The note records only these constraints and outcomes to keep the record minimal and verifiable.
