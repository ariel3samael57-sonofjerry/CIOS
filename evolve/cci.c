#include <math.h>
static double cci(const double *tp, int n) {
    if (n < 1) return 0.0;
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += tp[i];
    double sma = sum / n;
    double md = 0.0;
    for (int i = 0; i < n; i++) md += fabs(tp[i] - sma);
    md /= n;
    return (tp[n-1] - sma) / (0.015 * md);
}
double evolve_signal_cci(const double *high, const double *low, const double *close, int len) {
    if (len < 20) return 0.0;
    double tp[20];
    for (int i = 0; i < 20; i++) tp[i] = (high[i] + low[i] + close[i]) / 3.0;
    return cci(tp, 20);
}
double cci_zero_cross(const double *tp, int len, int period) {
  if (len < period) return 0.0;
  double sma = 0.0, md = 0.0;
  for (int i = len - period; i < len; i++) sma += tp[i];
  sma /= period;
  for (int i = len - period; i < len; i++) md += (tp[i] > sma ? tp[i] - sma : sma - tp[i]);
  double cci = (tp[len-1] - sma) / (0.015 * (md / period));
  return (cci > 0.0 ? 1.0 : (cci < 0.0 ? -1.0 : 0.0));
}
