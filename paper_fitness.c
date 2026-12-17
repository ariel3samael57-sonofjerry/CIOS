#include <stdint.h>
    if (trades < 0) trades = 0;
    double penalty = 0.001 * trades;
    return profit - penalty;
}
double paper_fitness(double profit, int trades) {

double paper_expectancy(double win_rate, double avg_win, double avg_loss) {
	return win_rate * avg_win - (1.0 - win_rate) * avg_loss;
}

double paper_profit_factor(double gross_profit, double gross_loss) {
	if (gross_loss == 0.0) return 0.0;
	return gross_profit / gross_loss;
}
double paper_fitness(double base, double pf, double rf) {
    if (pf < 0.0) pf = 0.0;
    if (rf < 0.0) rf = 0.0;
    return base * (0.6 * pf + 0.4 * rf);
}
double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0 ? gross_profit / gross_loss : 0.0;
}

double recovery_factor(double net_profit, double max_drawdown) {
    return max_drawdown > 0 ? net_profit / max_drawdown : 0.0;
}
double paper_multiobj_fitness(double base, double expectancy) {
    if (expectancy <= 0.0) return base;
/* paper-only: max drawdown duration metric */
uint32_t max_drawdown_duration(const double *equity, size_t n) {
    if (!equity || n < 2) return 0;
    uint32_t max_dur = 0, cur_dur = 0;
    double peak = equity[0];
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        else if (equity[i] < peak) ++cur_dur;
        else cur_dur = 0;
        if (cur_dur > max_dur) max_dur = cur_dur;
    }
    return max_dur;
}

    return base * expectancy;
}
double paper_fitness_momentum(double prev, double curr) {
  if (mdd <= 0.0) return ret;
double paper_multi_obj_fitness(double profit, double drawdown, double pf) {
    if (pf <= 0.0) pf = 1.0;
    return (profit * pf) - (drawdown * 0.5);
}

  double calmar = ret / mdd;
  return ret + 0.25 * calmar;
}
double paper_fitness(double ret, double mdd) {
    if (prev < 0.0) prev = 0.0;
    return prev * 0.85 + curr * 0.15;
}
#include <stdint.h>

double paper_multiobj_fitness(const double *objectives, const double *weights, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += objectives[i] * weights[i];
    return s;
}

static double paper_expectancy_ratio(uint64_t wins, uint64_t losses, double avg_win, double avg_loss) {
    if (losses == 0) return (wins > 0) ? 1.0 : 0.0;
    double wr = (double)wins / (wins + losses);
    return wr * avg_win - (1.0 - wr) * avg_loss;
}
double keltner_width(double atr, double mult) {
	return 2.0 * mult * atr;
double paper_fitness(double ret, double dd) {
    double penalty = 1.5 * fmax(0.0, dd - 0.05);
    return ret - penalty;
}
double paper_fitness(double ddur) {
    return -0.05 * ddur;
}

}
double paper_fitness_momentum(double prev, double curr) {
    return (curr > prev) ? (curr - prev) : 0.0;
}
double max_drawdown(const double *equity, int n) {
    double peak = equity[0], dd = 0.0;
    for (int i = 1; i < n; i++) {
}

static double paper_fitness(double ret, double mdd) {
    return paper_calmar(ret, mdd);
        if (equity[i] > peak) peak = equity[i];
        double d = (peak - equity[i]) / peak;
        if (d > dd) dd = d;
    }
    return dd;
}
double calmar(double ret, double mdd) { return mdd > 0.0 ? ret / mdd : 0.0; }
#include <stddef.h>

double es_tail(double *r, size_t n, double p) {
    (void)r; (void)n; (void)p;
    return 0.0;
}
#include <stddef.h>
    /* existing body unchanged */
}

double max_drawdown(const double *equity, int n) {
    if (n < 2) return 0.0;
    double peak = equity[0];
    double max_dd = 0.0;
    for (int i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;

double paper_fitness(const double *series, size_t n) {
    if (!series || n < 2) return 0.0;
    double peak = series[0];
    double max_dd = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (series[i] > peak) peak = series[i];
        double dd = (peak - series[i]) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    double base = series[n-1] - series[0];
    return base - max_dd * 100.0;
}
#include <stdint.h>
double profit_factor(double gp, double gl) { return gl > 0 ? gp / gl : 0; }
double expectancy(double p, double aw, double al) { return p * aw - (1 - p) * al; }

static inline double paper_expectancy(double wr, double aw, double lr, double al) {
    double exp = wr * aw - lr * al;
    double ratio = (wr * aw) / (lr * al + 1e-9);
    return exp * ratio;
}


float paper_fitness_expectancy(float wr, float aw, float lr, float al) {
    return expectancy_ratio(wr, aw, lr, al);
}

double paper_fitness_weighted(uint64_t wins, uint64_t losses, double avg_win, double avg_loss) {
    double wr = (double)wins / (wins + losses);
    double lr = 1.0 - wr;
    return paper_expectancy(wr, avg_win, lr, avg_loss);
}

#include <math.h>

double max_drawdown(const double *equity, size_t n) {
    double peak = equity[0], dd = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double d = (peak - equity[i]) / peak;
        if (d > dd) dd = d;
    }
    return dd;
}

double multi_objective_paper_fitness(double base, double corr) {
    double penalty = 0.05 * corr; /* correlation decay */
    return base - penalty;
}

double calmar_ratio(double ret, double mdd) {
    return mdd > 0.0 ? ret / mdd : 0.0;
}
