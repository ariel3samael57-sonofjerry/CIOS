int wfo_ema_paper(double *p, int n, int f, int s, int w) {
  if (n < w + 2) return 0;
  double ef = p[0], es = p[0];
  for (int i = 1; i < w; i++) {
    ef = ef * (2.0 / (f + 1)) + p[i] * (2.0 / (f + 1));
    es = es * (2.0 / (s + 1)) + p[i] * (2.0 / (s + 1));
  }
  int sig = 0;
  for (int i = w; i < n; i++) {
    ef = ef * (2.0 / (f + 1)) + p[i] * (2.0 / (f + 1));
    es = es * (2.0 / (s + 1)) + p[i] * (2.0 / (s + 1));
    if (ef > es) sig = 1; else if (ef < es) sig = -1;
  }
  return sig;
}
