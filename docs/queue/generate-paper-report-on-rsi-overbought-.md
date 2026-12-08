# Generate Paper Report On Rsi Overbought 

<!-- drafted by the CIOS dev queue (job #4418, model tier large); merged on green CI, reported -->
## Generate paper report on RSI overbought/oversold regime statistics

This section produces a backtest summary for RSI overbought and oversold regime statistics on paper data only. The process runs exclusively in testnet environments with no connection to live markets or external accounts. Execution begins with the cios-model and follows the ordered fallback sequence of gemini, groq, openrouter, and local inference when needed. All inputs derive from historical price series stored in kernel-accessible buffers. Output consists of regime counts, duration statistics, and transition frequencies expressed as plain numeric summaries. The report remains limited to 300 words and uses only ASCII punctuation. Each step records results in additive journal entries without overwriting prior files. Validation confirms that no wallet references, key material, or live-order commands appear in the generated text. The summary supports later analysis by other queue jobs while respecting load limits on the host system.
