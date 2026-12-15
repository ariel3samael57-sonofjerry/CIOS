double cmf_paper(double *high, double *low, double *close, double *vol, int n, int len) {
  double num = 0, den = 0;
  for (int i = len - n; i < len; i++) {
    double m = ((close[i] - low[i]) - (high[i] - close[i])) / (high[i] - low[i]) * vol[i];
    num += m; den += vol[i];
  }
  return den ? num / den : 0;
}

#include "cios.h"

int krakenbot_paper_bar_period(int p) {
    if (p < 1 || p > 1440) return -1;
    cios_set_backtest_mode(PAPER);
    return cios_set_bar_aggregation(p);
}
