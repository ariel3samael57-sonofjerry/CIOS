#include <stdint.h>

int walkforward_hybrid_test(void) {
    /* paper-only walk-forward: breakout vs mean-reversion */
    int64_t price[4] = {100, 105, 102, 110};
    int breakout = 0, meanrev = 0;
    for (int i = 1; i < 4; i++) {
        if (price[i] > price[i-1] + 3) breakout++;
        else if (price[i] < price[i-1] - 3) meanrev++;
    }
    return (breakout > meanrev) ? 1 : 0; /* returns 1 on paper success */
}
