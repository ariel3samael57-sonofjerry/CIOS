/* Paper Kraken: consecutive win streak limit fitness term */
static int win_streak_limit = 3;
int kraken_fitness_streak(int wins) { return wins > win_streak_limit ? 0 : 1; }
#include <stdint.h>

static int32_t kraken_fitness(int32_t base, int32_t drawdown) {
    if (drawdown < 0) drawdown = 0;
    int32_t penalty = (drawdown * 3) / 2;
    int32_t fit = base - penalty;
    return fit < 0 ? 0 : fit;
}

static uint64_t drawdown_duration(uint64_t peak_ts, uint64_t trough_ts, uint64_t recover_ts) {
    if (recover_ts <= trough_ts) return 0;
    return recover_ts - peak_ts;
}

double paper_fitness_drawdown(uint64_t peak, uint64_t trough, uint64_t recover) {
    return (double)drawdown_duration(peak, trough, recover);
}
#include <stdint.h>

double kraken_fitness(double profit_factor, double max_dd) {
    if (max_dd <= 0.0) max_dd = 0.0001;
    return profit_factor / (1.0 + max_dd);
}
#include <stdint.h>

/* Paper Kraken: multi-objective fitness, profit-factor weighted */
double kraken_fitness(double profit, double pf, double dd, double trades) {
    if (trades < 1.0) return 0.0;
    double obj = 0.6 * pf + 0.3 * (profit / (dd + 1.0)) + 0.1 * (trades / 100.0);
    return obj > 0.0 ? obj : 0.0;
}
