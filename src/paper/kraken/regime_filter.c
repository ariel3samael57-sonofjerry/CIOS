#include <stdint.h>

static int viterbi_regime(const double *obs, int n, int *states) {
  if (n < 2) return 0;
  double bull = 0.0, bear = 0.0;
  for (int i = 0; i < n; i++) {
    if (obs[i] > 0.0) bull += obs[i]; else bear -= obs[i];
  }
  int regime = (bull > bear) ? 1 : 0;
  for (int i = 0; i < n; i++) states[i] = regime;
  return regime;
}

int kraken_paper_regime(const double *returns, int len, int *out_states) {
  if (!returns || !out_states || len <= 0) return -1;
  return viterbi_regime(returns, len, out_states);
}
