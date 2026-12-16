static double cci(double *tp, int n, double md) {
    if (n < 1) return 0.0;
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += tp[i];
    double sma = sum / n;
    double dev = 0.0;
    for (int i = 0; i < n; i++) dev += (tp[i] > sma ? tp[i] - sma : sma - tp[i]);
    if (md == 0.0) md = dev / n;
    return (tp[n-1] - sma) / (0.015 * md);
}
#include <stddef.h>
double cci(const double *tp, size_t n, double sma, double md) {
    if (!n || !md) return 0.0;
    return (tp[n-1] - sma) / (0.015 * md);
}
#include <math.h>

static double mean_dev(const double *tp, double sma, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += fabs(tp[i] - sma);
    return s / n;
}

double cci(const double *high, const double *low, const double *close, int len, int period) {
    if (len < period) return 0.0;
    double tp[period];
    double sum = 0.0;
    for (int i = 0; i < period; i++) {
        tp[i] = (high[len-period+i] + low[len-period+i] + close[len-period+i]) / 3.0;
        sum += tp[i];
    }
    double sma = sum / period;
    double md = mean_dev(tp, sma, period);
    double last_tp = tp[period-1];
    return (last_tp - sma) / (0.015 * md);
}
