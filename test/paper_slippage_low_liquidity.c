#include <assert.h>
#include "slippage.h"

int main(void) {
    double price = 100.0;
    double vol = 0.01;
    double liq = 500.0;
    double slip = compute_slippage(price, vol, liq);
    assert(slip > 0.05 && slip < 0.5);
    return 0;
}
