#include <stdint.h>

typedef struct {
    uint64_t price;
    uint64_t volume;
} Trade;

double vwap_deviation(const Trade *trades, uint32_t count, uint64_t ref_price) {
    if (count == 0 || ref_price == 0) return 0.0;

    uint64_t total_vol = 0;
    uint64_t sum_pv = 0;

    for (uint32_t i = 0; i < count; i++) {
        total_vol += trades[i].volume;
        sum_pv += trades[i].price * trades[i].volume;
    }

    if (total_vol == 0) return 0.0;

    double vwap = (double)sum_pv / (double)total_vol;
    double ref = (double)ref_price;

    return (vwap - ref) / ref;
}
