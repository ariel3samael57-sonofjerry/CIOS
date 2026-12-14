#include <assert.h>
int main(void) {
    double ema_fast = 100.0, ema_slow = 101.0;
    double price = 102.0, slip = 0.01;
    int cross = 0;
    if (ema_fast > ema_slow && price > ema_slow * (1.0 + slip)) cross = 1;
    assert(cross == 1);
    return 0;
}
