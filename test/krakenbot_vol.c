#include <stdint.h>

static int vol_breakout(int *prices, int n, int lookback) {
    if (n < lookback + 1) return 0;
    int hi = 0, lo = 0x7fffffff;
    for (int i = n - lookback - 1; i < n - 1; i++) {
        if (prices[i] > hi) hi = prices[i];
        if (prices[i] < lo) lo = prices[i];
    }
    return prices[n-1] > hi || prices[n-1] < lo;
}

int main(void) {
    int p[] = {100,101,102,103,104,105,106,107,108,109,110};
    return vol_breakout(p, 11, 5) ? 0 : 1;
}
