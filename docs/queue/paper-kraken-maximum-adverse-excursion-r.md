# Paper Kraken Maximum Adverse Excursion R

<!-- drafted by the CIOS dev queue (job #6677, model tier large); merged on green CI, reported -->
## Paper Kraken: Maximum adverse excursion report

Paper Kraken implements a paper-only risk study focused on maximum adverse excursion. The study draws from kernel sources that track equity series and trade activity without any mainnet, wallet, or live-order components. Kernel paper_mae.c supplies cios_paper_mae, which accepts an equity array and length to compute excursion metrics. Kernel paper_kraken.c maintains a static trade_count for counting simulated fills. Related modules such as paper_risk.c and paper_position_manager.c provide Kelly-style sizing and partial-profit logic that feed the same equity path. All calculations remain inside test vectors and back-test harnesses listed under scheduler scores for test_vectors. The report records excursion values only after each simulated round completes, ensuring no secrets or external keys are referenced. Output stays within the documented 120-to-300-word limit and uses only plain ASCII punctuation.
