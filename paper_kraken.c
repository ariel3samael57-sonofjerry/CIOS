#include <stdint.h>

static int cointegrate(double *x, double *y, size_t n, double *beta) {
    if (n < 2) return 0;
    double sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
    for (size_t i = 0; i < n; i++) {
        sumx += x[i]; sumy += y[i];
        sumxy += x[i]*y[i]; sumx2 += x[i]*x[i];
    }
    *beta = (n*sumxy - sumx*sumy) / (n*sumx2 - sumx*sumx);
    return 1;
}

int backtest_pairs(double *px, double *py, size_t len) {
    double beta;
    if (!cointegrate(px, py, len, &beta)) return 0;
    return (beta > 0.5 && beta < 2.0) ? 1 : 0;
}
#include <stdint.h>

uint64_t drawdown_recovery_time(double peak, double trough, double rate) {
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
