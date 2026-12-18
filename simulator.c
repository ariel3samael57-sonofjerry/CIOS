int partial_profit(double price, double entry, double pct, double size) {
  if (price >= entry * (1.0 + pct / 100.0))
    return (int)(size * 0.5);
  return 0;
}
