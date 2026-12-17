#include <stdint.h>

static int64_t prev_adl = 0;

int64_t adl_update(int64_t high, int64_t low, int64_t close, int64_t vol) {
    if (high == low) return prev_adl;
    int64_t mfm = ((close - low) - (high - close)) / (high - low);
    int64_t mfv = mfm * vol;
    prev_adl += mfv;
    return prev_adl;
}
