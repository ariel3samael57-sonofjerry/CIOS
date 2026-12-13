int kraken_rsi_period(double vol) {

  if (vol > 0.02) return 7;
  if (vol > 0.01) return 14;
  return 21;
}
