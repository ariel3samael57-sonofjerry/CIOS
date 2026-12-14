#include <stdint.h>

static uint32_t mc_pos_size(uint32_t equity, uint32_t risk_bps, uint32_t sims) {
    uint32_t sum = 0;
    for (uint32_t i = 0; i < sims; i++) {
        uint32_t r = (i * 1103515245u + 12345u) & 0xffff;
        uint32_t loss = (r * risk_bps) >> 16;
        if (loss < equity) sum += equity - loss;
    }
    return sum / sims;
}

int main(void) {
    uint32_t res = mc_pos_size(100000, 200, 1000);
    return (res > 80000) ? 0 : 1;
}
