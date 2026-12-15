#include <stdint.h>

static int test_position_sizing(void) {
    double equity = 10000.0;
    double lev_cap = 5.0;
    double risk = 0.02;
    double price = 50000.0;
    double notional = equity * risk * lev_cap;
    double size = notional / price;
    if (size <= 0.0 || size > (equity * lev_cap / price)) return 1;
    return 0;
}

int main(void) {
    return test_position_sizing();
}
