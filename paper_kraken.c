#include <stdint.h>

uint64_t drawdown_recovery_time(double peak, double trough, double rate) {
    if (mdd < 0.0) mdd = 0.0;
    if (rate <= 0.0 || trough >= peak) return 0;
    double dd = peak - trough;
    return (uint64_t)(dd / rate);
}

static uint64_t mc_seed = 0x123456789abcdef0ULL;

static uint64_t mc_rand(void) {
    mc_seed = mc_seed * 6364136223846793005ULL + 1;
    return mc_seed;
}

void paper_kraken_pareto(void) {
}
