double cios_vwap(const double *price, const double *vol, int n) {
    double pv = 0.0, vsum = 0.0;
    for (int i = 0; i < n; i++) {
        pv += price[i] * vol[i];
        vsum += vol[i];
    }
    return vsum > 0.0 ? pv / vsum : 0.0;
}
#include <stddef.h>

/* paper-only VWAP stub; no mainnet, no keys */
double paper_vwap(const double *prices, const double *vols, size_t n) {
    (void)prices; (void)vols; (void)n;
    return 0.0;
}
double vwap_calc(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, vsum = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        vsum += volumes[i];
    }
    return vsum > 0.0 ? pv / vsum : 0.0;
}
