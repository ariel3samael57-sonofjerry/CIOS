#include <stdint.h>
#include <stddef.h>

uint32_t wf_contract_vol(const uint32_t *vol, size_t n, size_t min_win) {
    if (n < min_win) return 0;
    uint32_t sum = 0;
    size_t w = n;
    for (size_t i = 0; i < n; i++) {
        if (w > min_win) w--;
        sum += vol[i] / w;
    }
    return sum;
}
