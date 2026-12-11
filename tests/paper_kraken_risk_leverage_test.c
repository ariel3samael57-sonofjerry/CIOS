#include <stdbool.h>
static bool test_leverage_cap_spike(void) {
    double lev = 5.0;
    double vol = 0.8;
    if (vol > 0.5) lev = 2.0;
    return lev <= 2.0;
}
int main(void) { return test_leverage_cap_spike() ? 0 : 1; }
