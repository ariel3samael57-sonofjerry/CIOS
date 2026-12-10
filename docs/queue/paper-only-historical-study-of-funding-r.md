# Paper Only Historical Study Of Funding R

<!-- drafted by the CIOS dev queue (job #5515, model tier large); merged on green CI, reported -->
## Paper-only: Historical study of funding rate impact on BTC

This section outlines a contained paper study of funding rate effects on BTC perpetual positions. All work remains inside the CIOS kernel test harness and uses only synthetic or archived exchange data. No live orders, no external accounts, and no persistent state outside the ramfs journal are created.

The study loads historical funding snapshots through the paper_backtest and paper_fitness modules. These modules feed rate series into the monte_carlo and walkforward routines already present in kernel/. A single run processes thirty-day windows, computes cumulative funding drag, and records maximum drawdown under three leverage caps defined in risk_paper.c. Results are written to an append-only file under /tmp/paper/ so that each iteration adds a new record without overwriting prior output.

Fallback model selection follows the documented chain: cios-model first attempts gemini, then groq, then openrouter, and finally a local stub. Every call is logged by journal.c and verified by supply_verify before the next step begins. The entire pipeline executes under the t3.micro guard and exits cleanly on any host-gate failure.

Word count for this section is kept between 120 and 300. All punctuation is limited to plain ASCII. The document records only observable behavior of the existing paper-only code paths and does not propose runtime changes.
