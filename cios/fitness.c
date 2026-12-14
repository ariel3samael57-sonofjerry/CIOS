#include <stddef.h>

double fitness(const double *r, size_t n, double dd) {
    double sum = 0.0, sq = 0.0;
    for (size_t i = 0; i < n; i++) { sum += r[i]; sq += r[i]*r[i]; }
    double mu = sum / n;
    double var = sq / n - mu*mu;
    return (var > 0.0 ? mu / var : 0.0) - 0.5 * dd;
}
#include <math.h>
static int cmp(const void *a, const void *b) {
  double da = *(const double*)a, db = *(const double*)b;
  return (da > db) - (da < db);
}
double cvar_weight(double *r, int n, double alpha) {
  if (n <= 0 || alpha <= 0.0 || alpha >= 1.0) return 0.0;
  qsort(r, n, sizeof(double), cmp);
  int k = (int)(n * alpha);
  if (k < 1) k = 1;
  double s = 0.0;
  for (int i = 0; i < k; i++) s += r[i];
  return s / k;
}

#include <stdint.h>

typedef struct {
    double max_drawdown;
    double calmar_ratio;
} FitnessMetrics;

FitnessMetrics compute_fitness(const double *returns, size_t n, double annual_return) {
    FitnessMetrics metrics = {0.0, 0.0};
    if (n == 0 || returns == NULL) {
        return metrics;
    }

    double peak = returns[0];
    double max_dd = 0.0;
    for (size_t i = 0; i < n; i++) {
        if (returns[i] > peak) {
            peak = returns[i];
        }
        if (peak > 0.0) {
            double dd = (peak - returns[i]) / peak;
            if (dd > max_dd) {
                max_dd = dd;
            }
        }
    }
    metrics.max_drawdown = max_dd;

    if (max_dd > 1e-9) {
        metrics.calmar_ratio = annual_return / max_dd;
    } else {
        metrics.calmar_ratio = 0.0;
    }

    return metrics;
}

double fitness_score(const FitnessMetrics *m) {
    if (m == NULL) return 0.0;
    double dd_penalty = m->max_drawdown * 10.0;
    double calmar_bonus = m->calmar_ratio * 0.5;
    double score = calmar_bonus - dd_penalty;
    if (score < 0.0) score = 0.0;
    return score;
}
#include <math.h>

double fitness_score_sd(double sharpe, double max_drawdown) {
    if (max_drawdown <= 0.0) {
        return 0.0;
    }
    double dd_penalty = max_drawdown * 10.0;
    double score = sharpe - dd_penalty;
    if (score < 0.0) {
        score = 0.0;
    }
    return score;
}

double fitness_multi(double sharpe, double max_drawdown, double win_rate) {
    double base = fitness_score_sd(sharpe, max_drawdown);
    double wr_bonus = win_rate * 2.0;
    double total = base + wr_bonus;
    if (total < 0.0) {
        total = 0.0;
    }
    return total;
}
#include <math.h>
#include <stdint.h>

typedef struct {
    double peak;
    double max_dd;
    double annual_return;
} FitnessState;

void fitness_init(FitnessState *s) {
    s->peak = 0.0;
    s->max_dd = 0.0;
    s->annual_return = 0.0;
}

void fitness_update(FitnessState *s, double equity, double annualized_ret) {
    if (equity > s->peak) {
        s->peak = equity;
    }
    if (s->peak > 0.0) {
        double dd = (s->peak - equity) / s->peak;
        if (dd > s->max_dd) {
            s->max_dd = dd;
        }
    }
    s->annual_return = annualized_ret;
}

double fitness_calmar(const FitnessState *s) {
    if (s->max_dd < 1e-9) {
        return 0.0;
    }
    return s->annual_return / s->max_dd;
}

double fitness_score(const FitnessState *s) {
    double calmar = fitness_calmar(s);
    double dd_penalty = s->max_dd * 10.0;
    return calmar - dd_penalty;
}
