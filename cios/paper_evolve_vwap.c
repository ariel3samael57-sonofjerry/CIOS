#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint64_t price;
    uint64_t volume;
} PaperTrade;

typedef struct {
    uint64_t sum_pv;
    uint64_t sum_v;
} VWAPAccumulator;

void vwap_init(VWAPAccumulator *acc) {
    acc->sum_pv = 0;
    acc->sum_v = 0;
}

void vwap_add(VWAPAccumulator *acc, const PaperTrade *trade) {
    acc->sum_pv += trade->price * trade->volume;
    acc->sum_v += trade->volume;
}

uint64_t vwap_get(const VWAPAccumulator *acc) {
    if (acc->sum_v == 0) return 0;
    return acc->sum_pv / acc->sum_v;
}

int paper_evolve_vwap_test(void) {
    VWAPAccumulator acc;
    vwap_init(&acc);

    PaperTrade t1 = {100, 10};
    PaperTrade t2 = {200, 30};

    vwap_add(&acc, &t1);
    vwap_add(&acc, &t2);

    uint64_t vwap = vwap_get(&acc);
    if (vwap != 175) return 1;

    VWAPAccumulator empty;
    vwap_init(&empty);
    if (vwap_get(&empty) != 0) return 1;

    return 0;
}
