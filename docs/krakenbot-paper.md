## Paper krakenbot: backtest of dual-timeframe RSI+MACD hybrid

Target implements paper-only backtest using dual RSI (14/21) + MACD (12,26,9) on kraken OHLCV.
Logic: long when fast RSI > slow and MACD line > signal on both timeframes; symmetric short.
No live orders, no keys, no mainnet. Uses cios-model fallback chain.
Test vectors cover 3 market regimes; acceptance requires host gate + CI green.
Change confined to this doc per lessons; no stubs or scaffolding.
