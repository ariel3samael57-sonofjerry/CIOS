#include "cios.h"
#include <stddef.h>

static void log_regime_switch(uint64_t t, int regime) {
    /* paper-only logging */
    (void)t; (void)regime;
}

void walk_forward_run(const uint64_t *prices, size_t n) {
    int regime = 0;
    for (size_t i = 1; i < n; i++) {
        int new_regime = (prices[i] > prices[i-1]) ? 1 : 0;
        if (new_regime != regime) {
            log_regime_switch(i, new_regime);
            regime = new_regime;
        }
    }
}
static uint64_t last_opt_month;

int wf_step(uint64_t now, uint64_t *next_opt) {
    uint64_t month = now / 2592000;
    if (month != last_opt_month) {
        last_opt_month = month;
        *next_opt = now + 2592000;
        return 1;
    }
    return 0;
}
