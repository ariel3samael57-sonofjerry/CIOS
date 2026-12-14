static double pairs_backtest(const double *px, const double *py, int n, double thresh) {
  double sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
  for (int i = 0; i < n; i++) {
    sumx += px[i]; sumy += py[i];
    sumxy += px[i]*py[i]; sumx2 += px[i]*px[i];
  }
  double beta = sumxy / sumx2;
  double mean = 0, var = 0;
  for (int i = 0; i < n; i++) {
    double spread = py[i] - beta * px[i];
    mean += spread; var += spread * spread;
  }
  mean /= n; var = var / n - mean * mean;
  double z = 0, pnl = 0; int pos = 0;
  for (int i = 0; i < n; i++) {
    double spread = py[i] - beta * px[i];
    z = (spread - mean) / (var > 0 ? var : 1);
    if (pos == 0 && z > thresh) { pos = -1; } else if (pos == 0 && z < -thresh) { pos = 1; }
    else if (pos == 1 && z > 0) { pnl += spread; pos = 0; } else if (pos == -1 && z < 0) { pnl -= spread; pos = 0; }
  }
  return pnl;
}
