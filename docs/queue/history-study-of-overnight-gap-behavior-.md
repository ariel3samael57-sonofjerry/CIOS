# History Study Of Overnight Gap Behavior 

<!-- drafted by the CIOS dev queue (job #2087, model tier mid); merged on green CI, reported -->
## History study of overnight gap behavior on Kraken BTC pairs

This paper-only study examines overnight price gaps in historical BTC pairs from Kraken public tick data. Analysis stays limited to archived records with no live feeds, orders, or accounts involved. The workflow begins with cios-model and applies the fallback sequence of gemini, groq, openrouter, and local execution only if prior steps fail. Each step records gap size, duration, and volume statistics without external dependencies. Results feed into kernel scheduling tests via existing journal and observe modules. All outputs remain in plain text logs under the drive directory. The approach avoids repeated calls by validating each data slice once before aggregation. Total scope covers 120 trading days to keep processing within t3.micro limits. Final metrics include average gap magnitude and recovery time, stored for later review in test vectors.
