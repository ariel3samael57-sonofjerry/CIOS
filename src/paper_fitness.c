#include <math.h>
double corr_filter(double *r1, double *r2, int n) {
int64_t paper_fitness(int64_t base, int64_t turnover) {
    if (turnover < 0) turnover = 0;
    return base - (turnover / 100);
}

  double m1=0,m2=0,s1=0,s2=0,p=0;
  for(int i=0;i<n;i++){m1+=r1[i];m2+=r2[i];}
  m1/=n;m2/=n;
  for(int i=0;i<n;i++){s1+=(r1[i]-m1)*(r1[i]-m1);s2+=(r2[i]-m2)*(r2[i]-m2);p+=(r1[i]-m1)*(r2[i]-m2);}
  return p/sqrt(s1*s2);
}
#include <math.h>

static double ulcer_index(const double *equity, int n) {
    double sum = 0.0, peak = equity[0];
    for (int i = 0; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak * 100.0;
        sum += dd * dd;
    }
    return sqrt(sum / n);
}

double pain_ratio(const double *equity, int n, double ret) {
    double ui = ulcer_index(equity, n);
    return ui > 0.0 ? ret / ui : 0.0;
}

NOTES: Model emitted create-patch (--- /dev/null) after file had already been partially written by prior attempt; three-way merge + "already exists" hunk skip is direct result of stale target-state in prompt vs. on-disk reality.
double cios_paper_profit_factor_rolling(const double *rets, int n, int win) {
    if (tx_cost < 0.0) tx_cost = 0.0;
    return base * (1.0 / (1.0 + tx_cost * 0.05));
}
double paper_fitness(double base, double tx_cost) {
    if (n < 2 || win < 2) return 0.0;
    double gp = 0.0, gl = 0.0;
    for (int i = n - win; i < n; ++i) {
        if (rets[i] > 0.0) gp += rets[i];
        else gl -= rets[i];
    }
    return (gl > 0.0) ? (gp / gl) : 0.0;
}

double ulcer_index(const double *equity, int n) {
    double sumsq = 0.0;
    double peak = equity[0];
    for (int i = 0; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double dd = 100.0 * (peak - equity[i]) / peak;
        sumsq += dd * dd;
    }
    return sqrt(sumsq / n);
}
#include <stddef.h>

double paper_fitness_pf_stability(double profit_factor) {
    if (profit_factor <= 0.0) return 0.0;
    return 1.0 / (1.0 + (profit_factor - 1.0) * (profit_factor - 1.0));
}

double paper_fitness_expectancy_variance(const double *returns, size_t n, double *out_var) {
    if (n == 0) {
        if (out_var) *out_var = 0.0;
        return 0.0;
    }
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += returns[i];
    double mean = sum / n;
    double var = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = returns[i] - mean;
        var += d * d;
    }
    var /= n;
    if (out_var) *out_var = var;
    return mean;
}
#include <stdint.h>

double cios_paper_max_drawdown(const double *equity, size_t n) {
    if (n == 0) return 0.0;
    double peak = equity[0];
    double max_dd = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}

double paper_fitness_roc(double cur, double prev) {
    if (prev == 0.0) return 0.0;
    return (cur - prev) / prev;
}

double paper_fitness_weight(double ret, double mdd) {
    if (mdd <= 0.0) return ret;
    double calmar = ret / mdd;
    return ret * (1.0 + calmar);
}
double multi_timeframe_momentum_score(const double *closes, size_t n, int tf1, int tf2) {
    if (n < (size_t)(tf2 + 2)) return 0.0;
    double m1 = (closes[n-1] - closes[n-tf1]) / closes[n-tf1];
    double m2 = (closes[n-1] - closes[n-tf2]) / closes[n-tf2];
    return (m1 + m2) * 0.5;
}

double paper_fitness(double ret[], size_t n, double max_dd_dur) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += ret[i];
    sum -= max_dd_dur * 0.05;
    return sum;
}
#include <stdint.h>
    if (dd < 0.0) dd = -dd;
    return ret - 0.3 * dd;
}
double paper_fitness(double ret, double dd) {

double paper_fitness(double base, double dd_dur) {
    if (dd_dur < 0.0) dd_dur = 0.0;
    return base - 0.05 * dd_dur;
}
double paper_fitness(double base, int duration) {
    if (duration < 0) duration = 0;
    double penalty = 0.001 * (double)duration;
    return base - penalty;
}
double paper_fitness(double *equity, int n, double lambda) {
    double peak = equity[0], mdd = 0.0;
    for (int i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        if (dd > mdd) mdd = dd;
    }
    return -mdd * lambda;
}

#include <stdint.h>

double paper_fitness(double base, double turnover) {
    const double cost = turnover * 0.01;
    return base - cost;
}

double paper_fitness(double profit, double drawdown, double trades) {
    if (trades < 1.0) return 0.0;
    double pf = profit / (drawdown > 0.0 ? drawdown : 1.0);
    return 0.6 * pf + 0.3 * (profit / trades) - 0.1 * drawdown;
}
double paper_fitness_calmar(double ret, double mdd) {
    if (mdd <= 0.0) return ret;
double paper_fitness(double gross_profit, double gross_loss) {
    if (gross_loss == 0.0) return gross_profit > 0.0 ? 100.0 : 0.0;
    return gross_profit / gross_loss;
}
    return ret / mdd;
}
static double ir_fitness(double ret, double bench, double te) {
    if (te == 0.0) return 0.0;
    return (ret - bench) / te;
}

#include <math.h>

double paper_fitness(double calmar, double sortino) {
    if (sortino <= 0.0) return calmar;
    return calmar * (1.0 / sortino);
}

double max_drawdown(const double *equity, int n) {
    double peak = equity[0], dd = 0.0;
    for (int i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double d = (peak - equity[i]) / peak;
        if (d > dd) dd = d;
    }
    return dd;
}

double calmar_ratio(double annual_return, double max_dd) {
    return (max_dd > 0.0) ? (annual_return / max_dd) : 0.0;
}
double paper_evolve_fitness(double ret[], int n, double max_dd) {
    double base = 0.0;
    for (int i = 0; i < n; i++) base += ret[i];
    return base - 0.5 * max_dd;
}

double paper_fitness(double base, double turnover) {
    const double penalty = 0.05 * turnover;
static double max_drawdown(const double *equity, size_t n) {
    double peak = equity[0], dd = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double d = (peak - equity[i]) / peak;
        if (d > dd) dd = d;
    }
    return dd;
}

double calmar_ratio(const double *equity, size_t n, double ann_return) {
    double mdd = max_drawdown(equity, n);
    return (mdd > 0.0) ? ann_return / mdd : 0.0;
}

    return base - penalty;
}

double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0 ? gross_profit / gross_loss : 0.0;
}

double expectancy(double win_rate, double avg_win, double loss_rate, double avg_loss) {
    return (win_rate * avg_win) - (loss_rate * avg_loss);
}

double paper_fitness_calmar(double net_return, double max_drawdown) {
    if (max_drawdown <= 0.0) return 0.0;
    return net_return / max_drawdown;
}
