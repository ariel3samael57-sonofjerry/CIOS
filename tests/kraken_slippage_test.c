#include <stdio.h>
static double slippage_impact(double vol, double size) { return vol * size * 0.0005; }
int main(void) {
    if (slippage_impact(0.2, 10000) < 1.0) return 1;
    printf("paper kraken cost sensitivity: pass\n");
    return 0;
}
