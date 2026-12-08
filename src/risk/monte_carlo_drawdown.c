/* paper risk: Monte-Carlo drawdown distribution (freestanding C11) */
static unsigned long rng = 0x12345678UL;
static unsigned long rand32(void) { rng = rng * 6364136223846793005UL + 1; return rng >> 32; }
void mc_drawdown_dist(double *out, int n, double start, double mu, double sigma, int steps) {
  for (int i = 0; i < n; i++) {
    double bal = start, peak = start, dd = 0.0;
    for (int t = 0; t < steps; t++) {
      double r = mu + sigma * ((rand32() / 4294967296.0) - 0.5) * 2.0;
      bal *= (1.0 + r);
      if (bal > peak) peak = bal;
      double cur = (peak - bal) / peak;
      if (cur > dd) dd = cur;
    }
    out[i] = dd;
  }
}
