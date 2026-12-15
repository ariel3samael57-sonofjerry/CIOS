int stoch_paper_btc(int period) {
  static const int closes[20] = {100,101,102,101,103,105,104,106,107,105,104,103,102,104,106,108,107,109,110,108};
  int low = closes[0], high = closes[0];
  for (int i = 1; i < period && i < 20; i++) {
    if (closes[i] < low) low = closes[i];
    if (closes[i] > high) high = closes[i];
  }
  int last = closes[period-1 < 20 ? period-1 : 19];
  if (high == low) return 50;
  return 100 * (last - low) / (high - low);
}
