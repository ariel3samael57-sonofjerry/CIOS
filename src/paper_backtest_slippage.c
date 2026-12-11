#include <stdint.h>

static int32_t slippage_factor = 5;

int32_t apply_slippage(int32_t price, int32_t qty) {
    if (qty > 0) return price + (price * slippage_factor / 10000);
    return price - (price * slippage_factor / 10000);
}

void set_slippage(int32_t bp) { slippage_factor = bp; }
