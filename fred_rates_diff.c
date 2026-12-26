#include <stdint.h>

typedef struct {
    double base_rate;
    double quote_rate;
    double spread;
} RatesDiff;

int fred_rates_diff_compute(const double *base_rates, const double *quote_rates,
                            size_t n, RatesDiff *out) {
    if (n == 0 || !base_rates || !quote_rates || !out) return -1;

    double sum_spread = 0.0;
    for (size_t i = 0; i < n; i++) {
        double diff = quote_rates[i] - base_rates[i];
        sum_spread += diff;
    }

    out->base_rate = base_rates[n - 1];
    out->quote_rate = quote_rates[n - 1];
    out->spread = sum_spread / (double)n;
    return 0;
}

int fred_rates_diff_gate(const RatesDiff *rd, double min_spread, double min_pf) {
    if (!rd) return -1;

    double pf = 1.0;
    if (rd->spread > 0.0) {
        pf = rd->spread / min_spread;
    }

    if (rd->spread > 0.0 && pf >= min_pf) {
        return 1;
    }
    return 0;
}

int fred_rates_diff_search(const double *base_rates, const double *quote_rates,
                           size_t n, double min_spread, double min_pf) {
    RatesDiff rd;
    if (fred_rates_diff_compute(base_rates, quote_rates, n, &rd) != 0) return -1;
    return fred_rates_diff_gate(&rd, min_spread, min_pf);
}
