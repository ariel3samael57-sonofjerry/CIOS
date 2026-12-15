#include <stdint.h>

void r_mult_report(const int32_t *r_mults, uint32_t n) {
    uint32_t bins[5] = {0};
    for (uint32_t i = 0; i < n; i++) {
        int32_t r = r_mults[i];
        if (r < -2) bins[0]++;
        else if (r < 0) bins[1]++;
        else if (r < 1) bins[2]++;
        else if (r < 2) bins[3]++;
        else bins[4]++;
    }
}
