// paper_risk.c - Position sizing using Kelly criterion (paper/testnet only)
// No external dependencies, freestanding C11.

// Compute Kelly fraction given win probability (p), win payoff (b_win),
// and loss payoff (b_loss). All values are positive doubles.
// Returns fraction of capital to risk; if calculation yields negative,
// returns 0.0 to indicate no allocation.
static double kelly_fraction(double win_prob, double win_payoff, double loss_payoff) {
    // Guard against division by zero.
    if (win_payoff <= 0.0 || loss_payoff <= 0.0) {
        return 0.0;
    }
    double p = win_prob;
    double q = 1.0 - p;
    double b = win_payoff / loss_payoff; // net odds
    double f = (b * p - q) / b;
    if (f < 0.0) {
        return 0.0;
    }
    return f;
}

#include <stdint.h>

double fib_retracement(double high, double low, uint8_t lvl) {
    static const double r[] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};
    if (lvl > 6) return 0.0;
    return high - (high - low) * r[lvl];
}
double paper_risk_atr_size(double capital, double risk_pct, double atr) {
    if (atr <= 0.0) return 0.0;
    double risk_amt = capital * risk_pct;
    return risk_amt / atr;
}
#include <stdint.h>
#include <stddef.h>

uint64_t paper_max_drawdown_duration(const uint64_t *equity, size_t n) {
    if (!equity || n == 0) return 0;
    uint64_t peak = equity[0];
    uint64_t max_dur = 0;
    uint64_t cur_dur = 0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) {
            peak = equity[i];
            cur_dur = 0;
        } else {
            ++cur_dur;
            if (cur_dur > max_dur) max_dur = cur_dur;
        }
    }
    return max_dur;
}
#include <stdbool.h>

bool paper_risk_max_drawdown(double equity, double peak, double max_dd) {
    if (peak <= 0.0) return false;
    double dd = (peak - equity) / peak;
    return dd > max_dd;
}
/* paper risk: kelly approx */
double paper_kelly_size(double p, double b) {
    if (b <= 0.0) return 0.0;
    double q = 1.0 - p;
    double f = p - (q / b);
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}
#include <stdint.h>
static int32_t adx_slope_th = 25;
int paper_risk_adx_ok(int32_t slope) { return slope <= adx_slope_th; }
double paper_risk_position_size(double equity, double volatility, double target_vol) {
    if (volatility <= 0.0) return 0.0;
    double scale = target_vol / volatility;
    if (scale < 0.0) scale = 0.0;
    return equity * scale;
}
static double realized_vol(const double *rets, int n) {
double paper_risk_expectancy(double win_pnl, double loss_pnl) { return win_pnl + loss_pnl; }
double paper_risk_profit_factor(double gross_profit, double gross_loss) {
  if (gross_loss == 0.0) return 0.0;
  return gross_profit / gross_loss;
}
    double sum = 0.0, sq = 0.0;
    for (int i = 0; i < n; i++) { sum += rets[i]; sq += rets[i]*rets[i]; }
    double mean = sum / n;
    return (sq / n - mean*mean > 0.0) ? sqrt(sq / n - mean*mean) : 0.0;
}

double vol_target(double pos, const double *rets, int n, double tgt) {
    double rv = realized_vol(rets, n);
    return (rv > 0.0) ? pos * (tgt / rv) : pos;
}
#include <stdint.h>
double paper_kelly(double p, double b) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
#include <stdint.h>

/* paper only; simulation */
double paper_kelly_fraction(double p, double b) {
	if (b <= 0.0 || p <= 0.0 || p >= 1.0) return 0.0;
	double q = 1.0 - p;
	return (p * b - q) / b;
}
