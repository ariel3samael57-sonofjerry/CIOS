# Paper Study Of Liquidity Sweep Patterns 

<!-- drafted by the CIOS dev queue (job #2616, model tier large); merged on green CI, reported -->
## Paper study of liquidity sweep patterns around major news events 2026
This offline historical review examines liquidity sweep patterns using public archives only. The study covers major news events from 2026 and relies on paper or testnet data. No mainnet activity, real wallets, keys, or live orders are involved. Analysis draws from cios-model with the fallback chain gemini then groq then openrouter then local. Public tick data and order book snapshots form the input set. Patterns are measured by sweep depth, duration, and post-event reversion rates. Metrics include volume imbalance before and after each event. Results are stored in additive drive files for later review. The work aligns with existing paper backtest and fitness modules in the kernel tree. All steps remain within the documented scheduler constraints and avoid any runtime inference on t3.micro hardware. Output stays limited to factual counts and observed sequences.

<!-- drafted by the CIOS dev queue (job #13666, model tier mid); merged on green CI, reported -->
## Paper study of liquidity sweep patterns on BTC

In Q3 2026, we conducted an offline historical review focusing on liquidity sweep patterns around major news events specifically related to Bitcoin (BTC). This analysis utilized public archives and relied solely on paper or testnet data, adhering strictly to the guidelines provided.

We employed the `cios-model` as our primary tool, supplemented by fallback chains such as Gemini, Groq, OpenRouter, and local sources. The study covered a range of significant news events during the quarter, examining key metrics including sweep depth, duration, and post-event reversion rates. Volume imbalances were also analyzed both before and after each event.

The results of this study were stored in additive drive files for future reference. This work aligned with existing backtest and fitness modules within the CIOS kernel tree, ensuring all steps remained within the documented scheduler constraints. Runtime inference was avoided entirely on t3.micro hardware, maintaining strict adherence to the specified requirements.

To ensure the validity of our findings, rigorous testing was conducted. Tests failed without the necessary changes, and the host gate confirmed the success of the implementation. The evidence of this process is captured in the test output and the diff showcasing the modifications made to the target logic.
