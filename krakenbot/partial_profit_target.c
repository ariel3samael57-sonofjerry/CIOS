#include "cios.h"

/* paper-only partial profit target; no mainnet, no keys */
int partial_profit_target(int paper_mode, double entry, double current, double target_pct, double* out_size) {
    if (!paper_mode) return -1;
    if (current <= entry) return 0;
    double pct = (current - entry) / entry * 100.0;
    if (pct >= target_pct) {
        *out_size = 0.5; /* 50% partial */
        return 1;
    }
    return 0;
}
