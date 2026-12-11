int walkforward_adx(double *closes, int n, double *best_thresh) {
  double best = 0; int win = 0;
  for (double t = 10; t < 40; t += 2) {
    int w = 0;
    for (int i = 50; i < n-1; i += 20) {
      if (closes[i] > t) w++;
    }
    if (w > win) { win = w; best = t; }
  }
  *best_thresh = best; return win;
}
