double sharpe_decay(const double *r, int len, int win, double decay) {
  if (len < win || win < 2) return 0.0;
  double sum = 0.0, sq = 0.0;
  for (int i = len - win; i < len; ++i) {
    sum += r[i];
    sq += r[i] * r[i];
  }
  double mean = sum / win;
  double var = sq / win - mean * mean;
  double vol = var > 0.0 ? var : 1.0;
  double sharpe = mean / vol;
  double d = 1.0;
  for (int k = 0; k < win; ++k) d *= decay;
  return sharpe * d;
}
