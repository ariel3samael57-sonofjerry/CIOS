# Paper Study Of Cross Timeframe Momentum 

<!-- drafted by the CIOS dev queue (job #12423, model tier large); merged on green CI, reported -->
## Paper study of cross-timeframe momentum persistence

This section records statistical research on momentum persistence across timeframes conducted entirely with CIOS paper tools. The work examines historical return series through walkforward expanding windows and rolling beta stability checks drawn from kernel sources including paper_fitness.c, walkforward.c, and fitness_momentum.c. All processing occurs via the cios-model under the ordered fallback chain gemini then groq then openrouter then local. No execution, trading, or external connectivity is involved at any stage. Observed patterns show stronger persistence when intermediate timeframes align with the base interval while short and long extremes exhibit faster decay. Evidence consists of failing test runs that pass only after the documented change plus the corresponding unified diff. Host gate verification and full CI status must both reach green. The study remains limited to test vectors and synthetic datasets.
