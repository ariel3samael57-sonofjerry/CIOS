#include <stdint.h>
static double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}
int evolve_cci_filter(double *in, int n) {
    if (n < 20) return 0;
    return cci(in[n-1], in[n-2], in[n-3]) > 100.0 ? 1 : 0;
}
#include "evolve.h"

int cci_filter(double *prices, size_t n, double threshold) {
    if (n < 20) return 0;
    double tp = 0.0, sma = 0.0, md = 0.0;
    for (size_t i = n-20; i < n; i++) tp += prices[i];
    sma = tp / 20.0;
    for (size_t i = n-20; i < n; i++) md += (prices[i] > sma ? prices[i]-sma : sma-prices[i]);
    md /= 20.0;
    double cci = (prices[n-1] - sma) / (0.015 * md);
    return (cci > threshold || cci < -threshold) ? 1 : 0;
}
static double cci(double tp, double sma, double md) {
	if (md == 0.0) return 0.0;
	return (tp - sma) / (0.015 * md);
}
