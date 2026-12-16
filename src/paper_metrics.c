#include <stdint.h>
double profit_factor(double gp, double gl){return gl>0?gp/gl:0;}
double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0.0 ? gross_profit / gross_loss : 0.0;
}

double recovery_factor(double net_profit, double max_drawdown) {
    return max_drawdown > 0.0 ? net_profit / max_drawdown : 0.0;
}

double win_rate(uint32_t w, uint32_t t){return t>0?(double)w/t:0;}
#include <stdint.h>

double max_drawdown(const double *equity, int n) {
	double peak = equity[0];
	double dd = 0.0;
	for (int i = 1; i < n; i++) {
		if (equity[i] > peak) peak = equity[i];
		double cur = (peak - equity[i]) / peak;
		if (cur > dd) dd = cur;
	}
	return dd;
}

double recovery_factor(double profit, double dd) {
	return (dd > 0.0) ? (profit / dd) : 0.0;
}
#include <math.h>

double liquidity_adjusted_sharpe(double ret, double rf, double vol, double liq_factor) {
    if (vol <= 0.0 || liq_factor <= 0.0) return 0.0;
    double excess = ret - rf;
    double base_sharpe = excess / vol;
    return base_sharpe / liq_factor;
}
