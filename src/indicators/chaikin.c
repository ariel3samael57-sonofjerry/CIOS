#include <stdint.h>

static double cmf_sum(double *high, double *low, double *close, double *vol, int n, int p) {
    double sum = 0.0;
    for (int i = n - p; i < n; i++) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i])) / (high[i] - low[i]);
        sum += mfm * vol[i];
    }
    return sum;
}

double chaikin_money_flow(double *high, double *low, double *close, double *vol, int n, int p) {
    if (n < p) return 0.0;
    double num = cmf_sum(high, low, close, vol, n, p);
    double den = 0.0;
    for (int i = n - p; i < n; i++) den += vol[i];
    return den > 0.0 ? num / den : 0.0;
}
