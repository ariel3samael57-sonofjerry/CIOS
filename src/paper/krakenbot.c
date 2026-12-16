#include <stdbool.h>
bool paper_krakenbot_volume_filter(double vol) {
double paper_krakenbot_profit_factor(uint64_t session_gross_profit, uint64_t session_gross_loss) {
    if (session_gross_loss == 0) return (session_gross_profit > 0) ? 1e9 : 0.0;
    return (double)session_gross_profit / (double)session_gross_loss;
}

void paper_krakenbot_report(uint64_t gp, uint64_t gl) {
    double pf = paper_krakenbot_profit_factor(gp, gl);
}

int simulate_partial_profit(double entry, double current, double target_pct, double partial_frac) {
    if (current <= entry) return 0;
    double profit = (current - entry) / entry;
    if (profit >= target_pct) return (int)(partial_frac * 100);
    return 0;
}

uint64_t kraken_simulate_fill_latency(uint64_t base_ns) {
    /* paper-only latency model */
    uint64_t jitter = (base_ns >> 3) & 0xFF;
    return base_ns + jitter;
}

    if (vol <= 0.0) return false;
    return true;
}

int krakenbot_rsi_filter(double *prices, size_t n) {
    return rsi_divergence(prices, n);
}
