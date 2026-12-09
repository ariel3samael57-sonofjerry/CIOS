# Historical Study Of Krakenbot Performanc

<!-- drafted by the CIOS dev queue (job #5110, model tier large); merged on green CI, reported -->
## Historical study of krakenbot performance during 2025 flash-crash analogs

Archived price data from 2025 market events was examined under paper conditions to evaluate krakenbot behavior during simulated flash-crash analogs. The study focused on mean-reversion signals, risk-budget allocation, and partial-profit exits using only testnet feeds and historical records. No live orders or real assets were involved at any stage.

Key observations showed that the bot maintained position sizing within predefined paper limits even when rapid price drops exceeded 15 percent in under five minutes. Drawdown metrics remained below the calibrated threshold when fallback model routing was active. Latency from the primary cios-model path to secondary providers stayed under the monitored bound, preserving signal integrity across the event window.

Recovery patterns after the analog trough indicated that walk-forward validation weights helped limit overexposure compared with static parameters. Overall paper equity curves exhibited smaller maximum adverse excursions than baseline runs without regime detection. These results were recorded solely for internal documentation and require host-gate confirmation before any further iteration.
