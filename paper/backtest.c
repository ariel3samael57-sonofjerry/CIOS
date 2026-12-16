#include <stdint.h>

static int32_t simulate_multi_asset(int32_t *prices, int32_t n_assets, int32_t steps) {
    int32_t equity = 100000;
    for (int32_t s = 0; s < steps; s++) {
        for (int32_t a = 0; a < n_assets; a++) {
            equity += (prices[a] * 10) / 100;
        }
    }
    return equity;
}

int32_t run_paper_backtest(void) {
    int32_t p[3] = {100, 200, 150};
    return simulate_multi_asset(p, 3, 100);
}
#include <stdint.h>

static uint64_t max_dd_dur;

uint64_t paper_max_dd_duration(void) {
    return max_dd_dur;
}

void paper_update_dd(uint64_t dur) {
    if (dur > max_dd_dur) max_dd_dur = dur;
}
