int seal_hist_bin(double v, double lo, double hi, int n) {
  if (v < lo) return 0;
  if (v >= hi) return n - 1;
  return (int)((v - lo) / (hi - lo) * n);
}
