#include <stdint.h>

double cmf_paper(const double *h, const double *l, const double *c, const double *v, int n, int period) {
    if (n < period) return 0.0;
    double sum_mfv = 0.0, sum_v = 0.0;
    for (int i = n - period; i < n; i++) {
        double mfm = ((c[i] - l[i]) - (h[i] - c[i])) / (h[i] - l[i] + 1e-12);
        double mfv = mfm * v[i];
        sum_mfv += mfv;
        sum_v += v[i];
    }
    return sum_v > 0.0 ? sum_mfv / sum_v : 0.0;
}
#include <stdint.h>

double cios_chaikin_money_flow(const double *high, const double *low,
                               const double *close, const double *vol,
                               int len, int period) {
  if (period <= 0 || len < period) return 0.0;
  double sum_mfv = 0.0, sum_vol = 0.0;
  for (int i = len - period; i < len; i++) {
    double denom = high[i] - low[i];
    if (denom == 0.0) continue;
    double mfm = ((close[i] - low[i]) - (high[i] - close[i])) / denom;
    sum_mfv += mfm * vol[i];
    sum_vol += vol[i];
  }
  return (sum_vol > 0.0) ? (sum_mfv / sum_vol) : 0.0;
}
#include <stdint.h>
static double chaikin_mf(const double *h, const double *l, const double *c, const double *v, int n, int p) {
    double num=0, den=0;
    for(int i=n-p;i<n;i++){
        double mfv = (((c[i]-l[i])-(h[i]-c[i]))/(h[i]-l[i]))*v[i];
        num += mfv; den += v[i];
    }
    return den>0 ? num/den : 0;
}
double paper_evolve_fitness_input(const double *h, const double *l, const double *c, const double *v, int n) {
    return chaikin_mf(h,l,c,v,n,20);
}
#include <stdint.h>

double cmf(const double *high, const double *low, const double *close,
           const double *vol, int n, int period) {
    double sum_mfv = 0.0, sum_vol = 0.0;
    for (int i = n - period; i < n; i++) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i])) /
                     (high[i] - low[i]);
        double mfv = mfm * vol[i];
        sum_mfv += mfv;
        sum_vol += vol[i];
    }
    return sum_vol > 0.0 ? sum_mfv / sum_vol : 0.0;
}
