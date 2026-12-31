#include <stdint.h>
#include <stddef.h>

typedef struct {
    double vwap;
    double upper;
    double lower;
    int valid;
} vwap_bands_t;

static double sum_prices(const double *prices, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; ++i) s += prices[i];
    return s;
}

static double sum_volumes(const double *volumes, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; ++i) s += volumes[i];
    return s;
}

static double sum_pv(const double *prices, const double *volumes, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; ++i) s += prices[i] * volumes[i];
    return s;
}

vwap_bands_t vwap_bands_compute(const double *prices, const double *volumes, size_t n, double band_width) {
    vwap_bands_t out = {0.0, 0.0, 0.0, 0};
    if (n == 0 || band_width < 0.0) return out;

    double total_vol = sum_volumes(volumes, n);
    if (total_vol <= 0.0) return out;

    double total_pv = sum_pv(prices, volumes, n);
    out.vwap = total_pv / total_vol;
    out.upper = out.vwap + band_width;
    out.lower = out.vwap - band_width;
    out.valid = 1;
    return out;
}

int vwap_bands_in_range(const vwap_bands_t *b, double price) {
    if (!b->valid) return 0;
    if (price < b->lower || price > b->upper) return 0;
    return 1;
}
