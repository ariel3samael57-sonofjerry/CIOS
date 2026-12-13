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
