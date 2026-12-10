#include <assert.h>

static int momentum_osc(double *prices, int n, double *out) {
    if (n < 2) return 0;
    *out = prices[n-1] - prices[n-2];
    return 1;
}

int main(void) {
    double p[] = {100.0, 101.5};
    double r;
    assert(momentum_osc(p, 2, &r) == 1);
    assert(r == 1.5);
    return 0;
}
