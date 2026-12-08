double psar_trail(double af, double ep, double sar, double high, double low) {
  if (high > ep) ep = high;
  sar = sar + af * (ep - sar);
  if (low < sar) sar = low;
  return sar;
}
