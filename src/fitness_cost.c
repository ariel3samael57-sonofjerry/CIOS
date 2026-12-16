#include <stdint.h>

/* paper-only tx cost model for fitness */
int64_t adjust_fitness(int64_t base, int64_t gas, int64_t fee) {
    int64_t cost = gas + fee;
    if (cost < 0) cost = 0;
    int64_t adj = base - (cost / 100);
    return adj < 0 ? 0 : adj;
}
double tx_cost_model(double vol, double slip) {
    if (vol <= 0.0) return 0.0;
    return vol * slip * 0.0005 + vol * 0.0001;
}
