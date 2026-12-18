int dual_ma_crossover(const double *p, size_t n, size_t s, size_t l) {
  if (n < l || s >= l) return 0;
  double ma_s = 0, ma_l = 0;
  for (size_t i = n - l; i < n; ++i) {
    ma_l += p[i];
    if (i >= n - s) ma_s += p[i];
  }
  ma_s /= s; ma_l /= l;
  double ma_s_prev = 0, ma_l_prev = 0;
  for (size_t i = n - l - 1; i < n - 1; ++i) {
    ma_l_prev += p[i];
    if (i >= n - s - 1) ma_s_prev += p[i];
  }
  ma_s_prev /= s; ma_l_prev /= l;
  if (ma_s_prev <= ma_l_prev && ma_s > ma_l) return 1;
  if (ma_s_prev >= ma_l_prev && ma_s < ma_l) return -1;
  return 0;
}
