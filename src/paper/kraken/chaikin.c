#include <stdint.h>

/* paper-only CMF: no mainnet, no keys */
double cios_chaikin_money_flow(const double *high, const double *low,
                               const double *close, const double *vol,
                               uint32_t n, uint32_t len) {
    if (n == 0 || len < n) return 0.0;
    double ad_sum = 0.0, v_sum = 0.0;
    for (uint32_t i = len - n; i < len; ++i) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i])) /
                     (high[i] - low[i]);
        double adl = mfm * vol[i];
        ad_sum += adl;
        v_sum += vol[i];
    }
    return v_sum > 0.0 ? ad_sum / v_sum : 0.0;
}
