#include <stdint.h>
#include <stddef.h>

typedef struct {
    double price;
    double volume;
} Trade;

typedef struct {
    double vwap;
    double last_price;
    double deviation;
} VwapResult;

VwapResult compute_vwap(const Trade *trades, size_t count) {
    VwapResult res = {0.0, 0.0, 0.0};
    if (count == 0 || trades == NULL) {
        return res;
    }

    double sum_pv = 0.0;
    double sum_v = 0.0;

    for (size_t i = 0; i < count; i++) {
        sum_pv += trades[i].price * trades[i].volume;
        sum_v += trades[i].volume;
    }

    if (sum_v == 0.0) {
        return res;
    }

    res.vwap = sum_pv / sum_v;
    res.last_price = trades[count - 1].price;
    res.deviation = (res.last_price - res.vwap) / res.vwap;

    return res;
}

double vwap_deviation_pct(const Trade *trades, size_t count) {
    VwapResult res = compute_vwap(trades, count);
    return res.deviation * 100.0;
}
