#include <stdint.h>

static double simulate_fee_impact(uint32_t runs, double fee_bps, double vol) {
    double equity = 100.0;
    for (uint32_t r = 0; r < runs; r++) {
        double ret = ((double)(r % 100) - 50.0) * vol / 100.0;
        equity *= (1.0 + ret - fee_bps / 10000.0);
    }
    return equity;
}

int main(void) {
    double base = simulate_fee_impact(10000, 5, 0.02);
    double high = simulate_fee_impact(10000, 50, 0.02);
    return (base > high) ? 0 : 1;
}
