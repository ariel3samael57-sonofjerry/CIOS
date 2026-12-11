#include <stdint.h>

static int walkforward_2026q2(const uint8_t *prices, size_t n) {
    if (!prices || n < 4) return -1;
    size_t train = n / 2;
    size_t test = n - train;
    int regime = 0;
    for (size_t i = 0; i < test; i++) {
        if (prices[train + i] > prices[train + i - 1]) regime++;
    }
    return regime;
}

int main(void) {
    uint8_t p[] = {100,101,99,102,105};
    return walkforward_2026q2(p, 5) >= 0 ? 0 : 1;
}
