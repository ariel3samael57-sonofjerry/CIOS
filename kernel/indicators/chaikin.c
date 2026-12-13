#include <stdint.h>

double cios_chaikin_money_flow(const double *high, const double *low,
                               const double *close, const double *volume,
                               int period, int len) {
    if (period <= 0 || len < period) return 0.0;
    double num = 0.0, den = 0.0;
    for (int i = len - period; i < len; ++i) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i])) /
                     (high[i] - low[i] + 1e-12);
        num += mfm * volume[i];
        den += volume[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
