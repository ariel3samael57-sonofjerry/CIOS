#include <stdint.h>

typedef struct {
    uint64_t price;
    uint64_t volume;
} vp_bin_t;

static vp_bin_t bins[256];

void vp_update_session(uint64_t price, uint64_t vol) {
    uint8_t idx = (price >> 8) & 0xff;
    bins[idx].price = price;
    bins[idx].volume += vol;
}
