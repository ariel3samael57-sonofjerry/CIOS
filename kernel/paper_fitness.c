#include <stdint.h>
#include <stddef.h>

typedef struct {
    int64_t sum_x;
    int64_t sum_y;
    int64_t sum_xy;
    int64_t sum_x2;
    size_t n;
} lr_accum_t;

static inline void lr_accum_init(lr_accum_t *a) {
    a->sum_x = 0;
    a->sum_y = 0;
    a->sum_xy = 0;
    a->sum_x2 = 0;
    a->n = 0;
}

static inline void lr_accum_add(lr_accum_t *a, int64_t x, int64_t y) {
    a->sum_x += x;
    a->sum_y += y;
    a->sum_xy += x * y;
    a->sum_x2 += x * x;
    a->n++;
}

int64_t lr_slope_micro(const lr_accum_t *a) {
    if (a->n < 2) return 0;
    int64_t n = (int64_t)a->n;
    int64_t num = n * a->sum_xy - a->sum_x * a->sum_y;
    int64_t den = n * a->sum_x2 - a->sum_x * a->sum_x;
    if (den == 0) return 0;
    return (num * 1000000) / den;
}

int paper_fitness_pass(const int64_t *equity_curve, size_t len, int64_t min_slope_micro) {
    if (len < 2) return 0;
    lr_accum_t acc;
    lr_accum_init(&acc);
    for (size_t i = 0; i < len; i++) {
        lr_accum_add(&acc, (int64_t)i, equity_curve[i]);
    }
    int64_t slope = lr_slope_micro(&acc);
    return slope >= min_slope_micro;
}
#include <stdint.h>

double paper_fitness(double pf, double max_dd) {
    if (max_dd <= 0.0) return 0.0;
    return pf / max_dd;
}
double paper_fitness(const double *ret, int n) {
    double peak = 0.0;
    double mae = 0.0;
    for (int i = 0; i < n; i++) {
        if (ret[i] > peak) peak = ret[i];
        double exc = ret[i] - peak;
        if (exc < mae) mae = exc;
    }
    return mae * -0.5;
}
#include <stdint.h>

double paper_fitness(double winrate, double avg_win, double avg_loss, double gross_profit, double gross_loss) {
    double expectancy = (winrate * avg_win) - ((1.0 - winrate) * avg_loss);
    double pf = (gross_loss > 0.0) ? (gross_profit / gross_loss) : 0.0;
    return (expectancy * 0.6) + (pf * 0.4);
}

int paper_fitness_rolling_beta_stable(const double *betas, size_t n, double thresh) {
    if (n < 3) return 0;
    double var = 0.0, mean = 0.0;
    for (size_t i = 0; i < n; i++) mean += betas[i];
    mean /= n;
    for (size_t i = 0; i < n; i++) var += (betas[i] - mean) * (betas[i] - mean);
    return (var / n) < thresh;
}
double paper_sortino_rolling(const double *ret, int n, int w) {
  if (n < w || w < 2) return 0.0;
  double sum = 0.0, dd = 0.0;
  for (int i = n - w; i < n; i++) {
    sum += ret[i];
    if (ret[i] < 0.0) dd += ret[i] * ret[i];
  }
  double mean = sum / w;
  double downside = (dd > 0.0) ? sqrt(dd / w) : 1e-12;
  return mean / downside;
}

double paper_fitness_mae_penalty(double equity_curve[], size_t n, double threshold) {
    double mae = 0.0;
uint32_t cios_load_fitness_weights(const char *path) {
    (void)path;
    uint32_t w = 0;
    w |= (1u << 0); /* sharpe */
    w |= (1u << 1); /* maxdd */
    w |= (1u << 2); /* turnover */
    return w;
}

    double peak = equity_curve[0];
    for (size_t i = 1; i < n; ++i) {
        if (equity_curve[i] > peak) peak = equity_curve[i];
        double dd = peak - equity_curve[i];
        if (dd > mae) mae = dd;
    }
    return (mae > threshold) ? (mae - threshold) : 0.0;
}
static int cmp_dbl(const void *a, const void *b) {
  double da = *(const double*)a, db = *(const double*)b;
  return (da > db) - (da < db);
}
double momentum_percentile_rank(double *mom, size_t n, double val) {
  if (!n) return 0.0;
  /* insertion sort to avoid qsort dependency */
  for (size_t i=1; i<n; i++) {
    double t = mom[i]; size_t j=i;
    while (j && mom[j-1]>t) { mom[j]=mom[j-1]; j--; }
    mom[j]=t;
  }
  size_t k=0; while (k<n && mom[k]<val) k++;
  return (double)k / n;
}
double multi_objective_paper_fitness(double profit, double max_dd, double sharpe) {
    if (max_dd < 0.0) max_dd = 0.0;
    return profit * 0.6 - max_dd * 1.8 + sharpe * 0.4;
}
double paper_fitness(double base, double turnover) {
    const double penalty = 0.05 * turnover;
    return base - penalty;
}
static double downside_dev(const double *r, int n, double rf) {
    double sum = 0; int d = 0;
    for (int i = 0; i < n; i++) if (r[i] < rf) { double x = r[i]-rf; sum += x*x; d++; }
    return d ? sqrt(sum/d) : 0;
}
double sortino_fitness(const double *rets, int n, double rf) {
    double mu = 0; for (int i=0;i<n;i++) mu += rets[i]; mu /= n;
    double dd = downside_dev(rets, n, rf);
    return dd > 0 ? (mu - rf) / dd : 0;
}
#include <stdint.h>
#include <stddef.h>

typedef struct {
    double *equity_curve;
    size_t n_points;
    double risk_free_rate;
} fitness_input_t;

typedef struct {
    double calmar_ratio;
    double max_drawdown;
    double annualized_return;
    double fitness_score;
} fitness_output_t;

static double max_drawdown(const double *equity, size_t n) {
    double peak = equity[0];
    double max_dd = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}

static double annualized_return(const double *equity, size_t n, double rf) {
    if (n < 2) return 0.0;
    double total_return = (equity[n-1] - equity[0]) / equity[0];
    double years = (double)n / 252.0;
    if (years <= 0.0) return 0.0;
    double ann = pow(1.0 + total_return, 1.0 / years) - 1.0;
    return ann - rf;
}

void paper_fitness(const fitness_input_t *in, fitness_output_t *out) {
    if (!in || !out || !in->equity_curve || in->n_points < 2) {
        out->calmar_ratio = 0.0;
        out->max_drawdown = 1.0;
        out->annualized_return = 0.0;
        out->fitness_score = -1.0;
        return;
    }

    out->max_drawdown = max_drawdown(in->equity_curve, in->n_points);
    out->annualized_return = annualized_return(in->equity_curve, in->n_points, in->risk_free_rate);

    if (out->max_drawdown > 0.0) {
        out->calmar_ratio = out->annualized_return / out->max_drawdown;
    } else {
        out->calmar_ratio = out->annualized_return > 0.0 ? 1e6 : 0.0;
    }

    double dd_weight = 0.4;
    double calmar_weight = 0.6;
    double norm_dd = out->max_drawdown > 0.5 ? 0.5 : out->max_drawdown;
    double norm_calmar = out->calmar_ratio > 3.0 ? 3.0 : (out->calmar_ratio < -3.0 ? -3.0 : out->calmar_ratio);
    norm_calmar = (norm_calmar + 3.0) / 6.0;

    out->fitness_score = calmar_weight * norm_calmar - dd_weight * (norm_dd / 0.5);
}
#include "evolve.h"

double paper_expectancy(double win_rate, double avg_win, double avg_loss) {
    return (win_rate * avg_win) - ((1.0 - win_rate) * avg_loss);
}

double paper_profit_factor(double gross_profit, double gross_loss) {
    if (gross_loss == 0.0) return 0.0;
    return gross_profit / gross_loss;
}

static double max_drawdown_penalty(double equity[], size_t n) {
    double peak = equity[0], dd = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double cur = (peak - equity[i]) / peak;
        if (cur > dd) dd = cur;
    }
    return dd * 0.5;
}
