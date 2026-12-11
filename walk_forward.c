#include "cios.h"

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
