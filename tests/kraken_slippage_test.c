#include <assert.h>
static double slippage(double liq, double vol) {
    if (liq <= 0) return 1.0;
    double r = vol / liq;
    return r > 0.5 ? 0.5 : r;
}
int main(void) {
    assert(slippage(1000, 10) < 0.02);
    assert(slippage(100, 60) > 0.4);
    assert(slippage(0, 10) == 1.0);
    return 0;
}
#include <stdio.h>
static double slippage_impact(double vol, double size) { return vol * size * 0.0005; }
int main(void) {
    if (slippage_impact(0.2, 10000) < 1.0) return 1;
    printf("paper kraken cost sensitivity: pass\n");
    return 0;
}
