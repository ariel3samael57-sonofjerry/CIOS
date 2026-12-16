# Engineering Research Gap Report Template

<!-- drafted by the CIOS dev queue (job #14597, model tier large); merged on green CI, reported -->
## Engineering research gap report template

This template defines the required structure for documenting engineering research gaps in the CIOS kernel. Begin with a concise problem statement limited to observed behavior in kernel sources. Follow with a gap analysis that identifies missing logic in target files under kernel/. Specify the exact change needed as real implementation rather than placeholders. List required evidence including failing test output before the edit and passing output after. Require host gate verification plus full CI passage on the proposed diff. Note fallback model chain usage for generation. Restrict all references to paper or testnet contexts only. End with acceptance criteria that confirm the diff applies cleanly and the logic executes without stubs. Keep total length between 120 and 300 words using plain sentences and standard punctuation.
