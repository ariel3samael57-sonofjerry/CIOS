# Study Of Correlation Decay Between Major

<!-- drafted by the CIOS dev queue (job #7440, model tier large); merged on green CI, reported -->
## Study of correlation decay between major pairs during 2026 events

This study examines correlation decay between major pairs during documented 2026 events. Work uses only public historical data. All execution remains in paper or testnet settings with no mainnet access, real wallets, keys or live orders permitted. The cios-model handles computation through the ordered fallback chain of gemini, groq, openrouter and local execution. Real logic for decay measurement resides in the target module rather than stubs or comments. Tests are constructed to fail in the absence of the change. Acceptance requires both host gate passage and green CI status. Evidence takes the form of test output together with the exact diff that supplies the needed functionality. The resulting document records observed decay patterns and the conditions under which they appeared.
