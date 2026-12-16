#include <stdint.h>

static int32_t mean_rev_backtest(const int32_t *rates, int n) {
    int32_t sum = 0;
    for (int i = 1; i < n; i++) {
        int32_t delta = rates[i] - rates[i-1];
        if (delta < 0) sum += -delta;
    }
    return sum;
}

int main(void) { return 0; }
