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
#include <stdint.h>

typedef struct {
    uint64_t total_volume;
    uint64_t weighted_price_sum;
    uint64_t count;
} vwap_state_t;

void vwap_init(vwap_state_t *s) {
    s->total_volume = 0;
    s->weighted_price_sum = 0;
    s->count = 0;
}

void vwap_update(vwap_state_t *s, uint64_t price, uint64_t volume) {
    s->total_volume += volume;
    s->weighted_price_sum += price * volume;
    s->count++;
}

int64_t vwap_deviation_bps(const vwap_state_t *s, uint64_t current_price) {
    if (s->total_volume == 0) return 0;
    uint64_t vwap = s->weighted_price_sum / s->total_volume;
    return (int64_t)current_price - (int64_t)vwap;
}
