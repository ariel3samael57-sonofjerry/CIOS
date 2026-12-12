# Paper Kraken Fitness Study Of Expectancy

<!-- drafted by the CIOS dev queue (job #8346, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness study of expectancy vs win rate

Paper Kraken implements a controlled analysis of expectancy against win rate inside the evolve fitness pipeline. The study runs exclusively on paper data and testnet traces. It feeds historical series into multi-objective paper fitness and calmar weight functions to isolate how expectancy shifts under varying win rates. Fixed-point arithmetic keeps all calculations deterministic and reproducible across runs. Metrics include profit factor, maximum drawdown, and momentum oscillator outputs. Results feed the scheduler high-score table for milestone BORG and M10. Only changes that pass host gate checks and produce failing tests without the update are accepted. Evidence consists of test output logs plus the exact unified diff that alters the target logic. The process follows the fallback chain through cios-model instances. All activity remains additive to Drive files and respects the t3.micro load guard. No live orders or external keys are involved at any stage.
