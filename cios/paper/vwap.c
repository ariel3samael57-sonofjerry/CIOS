#include <stdint.h>

typedef struct {
    double price;
    uint64_t volume;
} Trade;

double vwap_deviation(const Trade *trades, size_t n, double ref_price) {
    if (n == 0 || ref_price == 0.0) return 0.0;

    double total_pv = 0.0;
    uint64_t total_v = 0;

    for (size_t i = 0; i < n; i++) {
        total_pv += trades[i].price * (double)trades[i].volume;
        total_v += trades[i].volume;
    }

    if (total_v == 0) return 0.0;

    double vwap = total_pv / (double)total_v;
    double deviation = vwap - ref_price;

    return deviation;
}
