/* paper-only CCI indicator; no mainnet, no keys, no live */
#include <stdint.h>
static double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}
/* paper cci indicator */
static double cci(double *tp, int n, double sma) {
    double md = 0.0;
    for (int i = 0; i < n; i++) md += (tp[i] > sma ? tp[i] - sma : sma - tp[i]);
    md /= n;
    return (tp[n-1] - sma) / (0.015 * md);
}
#include <math.h>
static double cci(const double *tp, const double *sma, const double *md, int n) {
static double mean(double *x, int n) {
    double s = 0.0; for (int i = 0; i < n; i++) s += x[i]; return s / n;
}

double cci_signal(double *tp, int n, int period) {
    if (n < period) return 0.0;
    double m = mean(tp + n - period, period);
    double md = 0.0;
    for (int i = n - period; i < n; i++) md += fabs(tp[i] - m);
    md /= period;
    if (md == 0.0) return 0.0;
    double cci = (tp[n-1] - m) / (0.015 * md);
    return (cci < -100.0) ? 1.0 : (cci > 100.0) ? -1.0 : 0.0;
}

    if (n <= 0 || md[n-1] == 0.0) return 0.0;
    return (tp[n-1] - sma[n-1]) / (0.015 * md[n-1]);
}
/* paper-only indicator: Paper or testnet only. No mainnet, no real wallets or keys, no secrets, no start-live. */
static double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}
