#include <stdbool.h>

static bool test_slippage_linear(void) {
    return (slippage_linear(1000, 0.01) == 10);
}

static bool test_slippage_sqrt(void) {
    return (slippage_sqrt(10000, 0.005) == 50);
}

int main(void) {
    if (!test_slippage_linear()) return 1;
    if (!test_slippage_sqrt()) return 1;
    return 0;
}
