# File origins

| cios_finance file | Ported from |
|---|---|
| strategies/base.py, strategies/families/* , ensemble/scorer.py, opportunity/candidate.py, integration/compat.py | kraken_alpha 13.0-reconstructed (unchanged except import paths) |
| strategies/registry.py | kraken_alpha alphas/registry.py + merged alphas |
| execution/authority.py | kraken_alpha execution/authority.py (+ intent `mode`) |
| integration/adapter.py | kraken_alpha integration/adapter.py (double-intent + sync-order fixes, PaperBroker, journal) |
| risk/governor.py | kraken_alpha risk/governor.py + NeoCortex RiskManager + GQS V2 Kelly |
| engine.py | kraken_alpha engine.py + shield + features |
| risk/sizing.py | GQS V2 RiskShieldV2, NeoCortex RiskManager |
| brain/hurst_fourier.py | GQS V4 brain_v4.AIBrainV4 (V1/V2 Hurst gates as parameter) |
| brain/ml.py | GQS V1 AI_Brain, V2 AI_Brain_V2, V3 AIBrain.ml_predict, kraken_ai_bot.train_adaptive_ai |
| brain/darwin.py | NeoCortex brain.DarwinNetwork / MarketCortex |
| strategies/merged.py | GQS V4 brain, kraken_price_predictor.CryptoPredictor, forex_com_ai_trade_bot.should_open_position, NeoCortex whale_imbalance |
| strategies/arbitrage.py | GQS V3 arbitrage.ArbitrageEngine, V4 main_v4 (missing arbitrage_v4), NeoCortex main |
| strategies/market_maker.py | GQS V4 market_maker_v4.MarketMakerV4 |
| shield/sentiment.py | GQS V1 RiskShield, V3 RiskShield, V4 ShieldV4, NeoCortex SentimentGuard |
| accounting/ledger.py | GQS V1 TaxAccountant, V2/V3 TaxAccountant, V4 AccountantV4, NeoCortex SovereignAccountant |
| connectors/ccxt_exchange.py | GQS V1 ExchangeConnector, V2 AsyncExchangeConnector, V3/V4 mains, kraken_ai_bot |
| connectors/kraken_rest.py | kraken_price_predictor.KrakenAPI (+ nonce store, timeout) |
| connectors/mt5.py | GQS V1/V2 connectors, forex_com_ai_trade_bot |
| connectors/universe.py, config/universe.json | GQS V1 get_top_500_universe, NeoCortex config/assets.json |
| features/indicators.py | all of the above (replaces pandas_ta) |
| metrics.py | GQS V1 main.py prometheus gauge |
| __main__.py | kraken_alpha botctl (argparse instead of click) |

Not ported, kept in legacy/ only: `forex_price_predictor.py` (an Alpha Vantage FX → crypto heuristic that overlaps the fractal-momentum alpha), the GQS install guides, the checklists, and `deployment_summary.txt`. Not copied at all: the Drive `data/*.csv` and `market_logic.db` (user trade data), the `.env` files, and `safety_log.txt`.
