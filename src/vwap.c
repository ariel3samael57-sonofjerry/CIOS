#include <stdint.h>
	double num = 0.0, den = 0.0;
	for (size_t i = 0; i < n; ++i) {
		num += prices[i] * volumes[i];
		den += volumes[i];
	}
	return den > 0.0 ? num / den : 0.0;
}
double vwap(const double *prices, const double *volumes, size_t n) {
double vwap_backtest(const double *px, const double *vol, size_t n) {
double cios_vwap(const double *prices, const double *volumes, size_t n) {
    if (!prices || !volumes || n == 0) return 0.0;
    double pv = 0.0, vsum = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        vsum += volumes[i];
    }
    if (vsum == 0.0) return 0.0;
    return pv / vsum;
}

    double num = 0.0, den = 0.0;
    for (size_t i = 0; i < n; ++i) {
        num += px[i] * vol[i];
        den += vol[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
#include <stddef.h>

double vwap(const double *prices, const double *volumes, size_t n) {
    double num = 0.0;
    double den = 0.0;
    for (size_t i = 0; i < n; ++i) {
        num += prices[i] * volumes[i];
        den += volumes[i];
    }
    return den != 0.0 ? num / den : 0.0;
}
