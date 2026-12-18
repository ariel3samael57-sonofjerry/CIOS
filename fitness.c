#include <stdint.h>

static double pf_weight(double gp, double gl) {
    if (gl <= 0.0) return (gp > 0.0) ? 1e9 : 0.0;
    return gp / gl;
}

double paper_fitness(double* rets, size_t n) {
    double gp = 0.0, gl = 0.0;
    for (size_t i = 0; i < n; i++) (rets[i] > 0 ? gp : gl) += rets[i] < 0 ? -rets[i] : rets[i];
    return pf_weight(gp, gl);
}
double fitness(double base, double corr, double lambda) {
    if (lambda < 0.0) lambda = 0.0;
    double pen = lambda * corr * corr;
    return base - pen;
}
double cios_fitness(double ret, double turnover) {
    const double penalty = 0.005 * turnover;
    return ret - penalty;
}
double fitness(double *r, int n, int max_cl) {
  double f = 0; int cl = 0;
  for (int i = 0; i < n; i++) {
    f += r[i];
    cl = r[i] < 0 ? cl + 1 : 0;
    if (cl > max_cl) f -= 0.1 * (cl - max_cl);
  }
  return f;
}
double fitness(double pnl, double drawdown_duration) {
    double base = pnl;
    if (drawdown_duration > 0.0) {
        base -= drawdown_duration * 0.05;
    }
    return base;
}
double max_adverse_excursion(const double *pnl, int n) {
	double peak = 0.0;
	double mae = 0.0;
	for (int i = 0; i < n; i++) {
		if (pnl[i] > peak) peak = pnl[i];
		double dd = peak - pnl[i];
		if (dd > mae) mae = dd;
	}
	return mae;
}
double paper_mo_fitness(double profit, double drawdown, double factor) {
#include <stdint.h>
double multi_objective_fitness(double profit_factor, double max_drawdown) {
    if (max_drawdown <= 0.0) return 0.0;
    return profit_factor / max_drawdown;
}


static inline double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0.0 ? gross_profit / gross_loss : 0.0;
}

double fitness(double profit, double max_dd, double pf) {
    if (max_dd <= 0.0) return 0.0;
    return (profit / max_dd) * pf;
}

static inline double recovery_factor(double net_profit, double max_drawdown) {
    return max_drawdown > 0.0 ? net_profit / max_drawdown : 0.0;
}
  if (factor <= 0.0) factor = 1.0;
  return (profit * factor) - (drawdown * 0.5);
}
