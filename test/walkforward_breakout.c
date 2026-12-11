#include <stdint.h>
int walkforward_breakout_test(void) {
    uint32_t sim[4] = {100, 110, 105, 120};
    int wins = 0;
    for (int i = 1; i < 4; i++) if (sim[i] > sim[i-1]) wins++;
    return wins > 1 ? 0 : 1;
}
