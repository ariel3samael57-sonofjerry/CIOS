#include <stdint.h>

static int32_t aggregate(int32_t *tf, int n) {
    int32_t s = 0;
    for (int i = 0; i < n; i++) s += tf[i];
    return s / n;
}

int kraken_test(void) {
    int32_t frames[3] = {1, 0, -1};
    int32_t res = aggregate(frames, 3);
    return res == 0 ? 0 : 1;
}
