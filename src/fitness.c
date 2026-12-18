#include <stdint.h>

static double max_drawdown(const double *equity, int n) {
    double peak = 0.0, dd = 0.0, mdd = 0.0;
    for (int i = 0; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        dd = peak - equity[i];
        if (dd > mdd) mdd = dd;
    }
    return mdd;
}

double multi_objective_fitness(const double *rets, int n,
                               const double *weights, int nw) {
    if (n <= 0 || nw < 2) return 0.0;
    double eq = 0.0, fit = 0.0;
    double *equity = (double *)0; /* caller provides or static */
    for (int i = 0; i < n; i++) {
        eq += rets[i];
        fit += weights[0] * rets[i];
    }
    double mdd = max_drawdown(&eq, 1); /* placeholder for curve */
    fit -= weights[1] * mdd;
    return fit;
}
float fitness(float ret, float dd) {
    return ret - 0.5f * dd;
}
#include <stdint.h>

    if (dd < 0.0) dd = -dd;
double fitness(double pf, double mdd) {
    if (mdd <= 0.0) mdd = 0.0001;
    return pf / (1.0 + mdd);
}
double multi_fitness(double ret, double dd, double w) {
    if (dd < 0.0) dd = 0.0;
    return ret - w * dd;
}
double fitness(double ret, double turn) {
    return ret - 0.005 * turn;
double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0.0 ? gross_profit / gross_loss : 0.0;
}

double expectancy(double win_rate, double avg_win, double avg_loss) {
    return (win_rate * avg_win) - ((1.0 - win_rate) * avg_loss);
}

}
#include <math.h>

static double fitness_sortino(double ret, double dd) {
    return ret / (dd > 0 ? dd : 1e-9);
}

static double fitness_sharpe(double ret, double vol) {
    return ret / (vol > 0 ? vol : 1e-9);
}

double fitness_ablate(int use_sortino, double ret, double risk) {
    return use_sortino ? fitness_sortino(ret, risk) : fitness_sharpe(ret, risk);
}
double fitness(double ret, double max_dd) {
	if (max_dd <= 0.0)
		return 0.0;
	return ret / max_dd; /* Calmar term for paper evolve */
}
#include <stdint.h>

double evaluate_fitness(double pnl, double max_dd) {
    const double MAX_DD = 0.2;
    if (max_dd > MAX_DD) return 0.0;
    return pnl;
}

double cios_fitness(double base, double tx_cost) {
    if (tx_cost < 0.0) tx_cost = 0.0;
    return base - (0.05 * tx_cost);
}
#include "fitness.h"

double multi_objective_fitness(double returns[], double drawdowns[], size_t n) {
    if (n == 0) return 0.0;
    double calmar = 0.0, sortino = 0.0;
    double sum_ret = 0.0, sum_dd = 0.0, downside = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum_ret += returns[i];
        if (drawdowns[i] > 0) sum_dd += drawdowns[i];
        if (returns[i] < 0) downside += returns[i] * returns[i];
    }
    double avg_ret = sum_ret / n;
    double max_dd = sum_dd / n;
    calmar = (max_dd > 0) ? avg_ret / max_dd : 0.0;
    sortino = (downside > 0) ? avg_ret / sqrt(downside / n) : 0.0;
    return 0.6 * calmar + 0.4 * sortino;
}

double fitness_weight(double t, double r, double p) {
	return 0.5*t + 0.3*r + 0.2*p;
}

double multi_objective_paper_fitness(double perf, double turnover) {
    const double lambda = 0.1;
    return perf - lambda * turnover;
}
