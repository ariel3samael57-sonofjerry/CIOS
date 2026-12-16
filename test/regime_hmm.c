#include <stdbool.h>

bool regime_switch_backtest_hmm(int states, const double *obs, int n) {
    if (!obs || n < 2 || states < 2) return false;
    double p = 0.5;
    for (int i = 1; i < n; i++) p = (p * 0.6) + (obs[i] * 0.4);
    return p > 0.5;
}
