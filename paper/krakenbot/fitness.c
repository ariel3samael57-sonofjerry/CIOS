double expectancy(double winrate, double avgwin, double avgloss) {
    return (winrate * avgwin) - ((1.0 - winrate) * avgloss);
double vwap_deviation(double vwap, double price) {
    if (vwap == 0.0) return 0.0;
    return (price - vwap) / vwap;
}

}

double krakenbot_fitness(double *equity, int n, double lambda) {

double krakenbot_momentum_decay(double m, double d) {
    if (d <= 0.0) d = 0.995;
    return m * d;
}

double rsi_divergence(double *p, int n) {
  if (n < 14) return 0.0;
  double rs = 0.0, chg;
  for (int i = 1; i < 14; i++) { chg = p[i]-p[i-1]; rs += chg>0 ? chg : 0; }
  double rsi = 100.0 - 100.0/(1.0 + rs/14.0);
  return (rsi < 30.0 || rsi > 70.0) ? fabs(rsi-50.0)/50.0 : 0.0;
}

  if (n < 2) return 0.0;
  double peak = equity[0];
  double max_dd = 0.0;
  for (int i = 1; i < n; i++) {
    if (equity[i] > peak) peak = equity[i];
    double dd = (peak - equity[i]) / peak;
    if (dd > max_dd) max_dd = dd;
  }
  return -lambda * max_dd;
}

#include <math.h>

double sortino_weight(double *r, size_t n, double tgt) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = r[i] - tgt;
        if (d < 0) sum += d * d;
    }
    double dd = sqrt(sum / n);
    return dd > 0.0 ? 1.0 / dd : 0.0;
}
double omega_ratio(double *returns, int n, double threshold) {
    double gain = 0.0, loss = 0.0;
    for (int i = 0; i < n; i++) {
        double d = returns[i] - threshold;
        if (d > 0.0) gain += d;
        else loss -= d;
    }
    return loss > 0.0 ? gain / loss : 0.0;
}
#include <math.h>

static double calmar_sortino(double ret, double mdd, double downside_dev) {
    if (mdd <= 0.0 || downside_dev <= 0.0) return 0.0;
    double calmar = ret / mdd;
    double sortino = ret / downside_dev;
    return (calmar + sortino) * 0.5;
}
