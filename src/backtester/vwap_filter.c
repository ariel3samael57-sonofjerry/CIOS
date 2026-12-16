double vwap_dev_filter(double vwap, double px, double thr) {
  if (vwap == 0.0) return 0.0;
  double d = (px - vwap) / vwap;
  return (d > thr || d < -thr) ? 0.0 : 1.0;
}
