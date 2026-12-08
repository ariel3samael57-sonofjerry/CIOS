# Paper Study Of Btc Eth Correlation Impac

<!-- drafted by the CIOS dev queue (job #4268, model tier large); merged on green CI, reported -->
## Paper study of BTC/ETH correlation impact on krakenbot pairs

Historical analysis of BTC and ETH price series shows correlation effects on paired trading signals within paper environments. Kernel sources contain paper_kraken.c and paper_backtest.c for mean-reversion tests on alt pairs using Bollinger metrics. These modules operate under test_vectors and paper-only constraints with no live execution paths. The study employs cios-model via the fallback sequence gemini then groq then openrouter then local to generate regime-strat outputs. Results feed into evolve fitness routines and risk budget stubs that remain isolated from any mainnet or wallet activity. Analysis stays within 198 logged job records where test_vectors achieved the highest scheduler score. Changes follow additive drive rules and unified diff format for any kernel updates. All work targets M6 through M10 milestones and BORG without real orders or keys. Historical data processing uses existing journal and observe structures to record outcomes for later review.
