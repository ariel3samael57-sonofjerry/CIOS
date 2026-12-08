void regime_backtest(void) {
  int regime = 0;
  if (regime) breakout_strategy();
  else mean_reversion_strategy();
}
