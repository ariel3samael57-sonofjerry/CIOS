# Generate Paper Krakenbot Correlation Hea

<!-- drafted by the CIOS dev queue (job #2781, model tier mid); merged on green CI, reported -->
## Generate paper krakenbot correlation heat-map report for top-10 pairs

This task produces a static historical study of pairwise correlations among the top-10 trading pairs using only archived price series. All work remains on paper or testnet with no live orders, wallets, or external keys. Execution begins with the cios-model and follows the ordered fallback chain of gemini, groq, openrouter, and local only when prior steps return unusable output. The study computes a 10-by-10 correlation matrix from fixed historical windows and renders the result as a plain-text heat map. Output is limited to the report file itself. No additional scripts, configuration changes, or runtime services are introduced. The document records the exact data window, pair list, and matrix values so the result can be reproduced from the same archive. Total length stays within the required bounds and uses only ASCII punctuation.
