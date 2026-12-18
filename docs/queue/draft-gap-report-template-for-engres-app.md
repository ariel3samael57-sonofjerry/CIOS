# Draft Gap Report Template For Engres App

<!-- drafted by the CIOS dev queue (job #15643, model tier large); merged on green CI, reported -->
## Draft gap report template for ENGRES apps

This section defines the required research process for identifying and closing gaps in ENGRES dimensional checks within CIOS. All work remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are permitted at any stage. Model queries follow the ordered fallback chain of cios-model, then gemini, groq, openrouter, and finally local execution when earlier options are unavailable.

A valid gap report begins with a clear statement of the missing logic in the target file. The report must demonstrate that the change supplies executable code rather than stubs or comments. Supporting evidence includes test output that fails before the edit and passes after it, plus confirmation that the host gate and CI pipeline both report green status. The diff itself serves as the final record of the precise modification applied.

Reports stay between 120 and 300 words, open with a level-two heading, and use only plain ASCII punctuation. No code fences appear in the finished document. Each submission records the model chain used and the exact test vectors that establish correctness.
