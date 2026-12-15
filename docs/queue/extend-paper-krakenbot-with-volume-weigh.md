# Extend Paper Krakenbot With Volume Weigh

<!-- drafted by the CIOS dev queue (job #12490, model tier large); merged on green CI, reported -->
## Extend paper krakenbot with volume-weighted average price study

The task integrates volume weighted average price computation into paper krakenbot processing of historical BTC fifteen minute data. All activity stays restricted to paper or testnet environments. Invocation occurs through cios-model under the ordered fallback of gemini, groq, openrouter, and local execution. The change places executable logic directly in the target module rather than placeholders or comments. New tests are constructed to fail until the modification is present. Both host gate verification and continuous integration runs must complete with green results. Evidence consists of captured test output paired with the exact unified diff that records the alteration. The document records only these steps and constraints to maintain a minimal, verifiable record.
