// paper-only grid search pop size
int evolve_grid(int minp, int maxp, int step) {
  int best = minp;
  for (int p = minp; p <= maxp; p += step) {
    int score = p * 2; // placeholder paper metric
    if (score > best) best = p;
  }
  return best;
}
