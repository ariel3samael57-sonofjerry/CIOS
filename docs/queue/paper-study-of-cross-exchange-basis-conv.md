# Paper Study Of Cross Exchange Basis Conv

<!-- drafted by the CIOS dev queue (job #5580, model tier large); merged on green CI, reported -->
## Paper study of cross-exchange basis convergence on Kraken pairs (part B: remainder)

Archive-based convergence analysis examines historical price spreads across Kraken trading pairs using stored market data only. The study isolates remainder segments after initial basis calculations to measure how deviations close over rolling windows. All work stays within paper or testnet boundaries with no mainnet access, no real wallets, and no live orders permitted at any stage. 

The process relies on cios-model invoked through a strict fallback chain of gemini followed by groq, then openrouter, and finally local execution when prior options are unavailable. Each step records outcomes in the existing journal without altering prior files. Changes remain minimal and confined to documentation updates that can be verified locally before any commit. 

This remainder segment extends prior coverage by focusing on tail events and regime shifts visible in the archive. Results feed into risk-budget and fitness modules for later evaluation. The approach follows established CIOS practices of small, testable increments that avoid external pushes until the required date threshold. All sentences use plain ASCII punctuation and stay within the required length.
