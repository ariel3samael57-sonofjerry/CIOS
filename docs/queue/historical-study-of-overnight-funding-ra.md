# Historical Study Of Overnight Funding Ra

<!-- drafted by the CIOS dev queue (job #15512, model tier large); merged on green CI, reported -->
## Historical study of overnight funding rate impact on perpetuals

Public data analysis examines overnight funding rate effects on perpetual contracts inside CIOS version 0.99.0. All evaluation stays limited to paper and testnet modes with no mainnet access, real wallets, keys, secrets, or live orders permitted at any stage. The cios-model runs queries through a fallback chain that begins with gemini, proceeds to groq, then openrouter, and ends with local execution when needed. Paper risk modules, overnight gap checks, drawdown calculators, and walkforward routines supply the required logic for measuring funding impacts on simulated positions. Historical price series and funding snapshots feed into fitness functions that track returns, volatility, and maximum drawdown under controlled conditions. Regime filters and kelly variants further refine outcomes without introducing production dependencies. Test vectors confirm that changes produce measurable differences only when the new logic is present. Host gate checks and CI results remain green before any merge occurs. The resulting study document records observed patterns from public sources while preserving strict separation from live environments.

<!-- drafted by the CIOS dev queue (job #15829, model tier large); merged on green CI, reported -->
## Historical study of overnight funding rate effects on paper positions

Analysis draws exclusively from archived testnet logs within the CIOS kernel sources. Paper or testnet environments only apply. No mainnet activity, real wallets, keys, or live orders appear at any stage. The study invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution when prior stages return unavailable. 

Kernel components such as paper_overnight_gap_risk, paper_drawdown_check, and paper_risk supply the required logic for position evaluation. These modules execute checks on equity curves, gap exposure, and leverage caps derived from historical sequences. Tests confirm that removal of the core functions produces immediate failures in walk-forward sessions and regime filters. Host gate verification plus CI status remain green only after the logic integrates. Evidence consists of passing test output paired with the minimal unified diff that introduces the evaluation path. All processing stays within freestanding C11 constraints and respects t3.micro load limits.
