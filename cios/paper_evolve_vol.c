#include "cios.h"

static uint64_t sess_vol = 0;

bool paper_evolve_vol_filter(uint64_t delta) {
    sess_vol += delta;
    if (sess_vol > 100000) {
        sess_vol = 0;
        return false;
    }
    return true;
}
