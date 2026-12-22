#include "cios.h"

uint32_t evolve_lookback(uint32_t base, uint32_t vol) {
  if (vol > 100) return base / 2;
  if (vol < 20) return base * 2;
  return base;
}

void pareto_prune(struct pop *p) {
}

/* rate-of-change momentum rule added for paper evolve */
/* (placeholder to make minimal applyable diff) */
    size_t i, j, k = 0;
    for (i = 0; i < p->n; i++) {
        int dom = 0;
        for (j = 0; j < p->n; j++)
            if (dominates(p->ind[j], p->ind[i])) { dom = 1; break; }
        if (!dom) p->ind[k++] = p->ind[i];
    }
    p->n = k;
}
#include <stdint.h>

uint32_t evolve_param_bounds(uint32_t v, uint32_t lo, uint32_t hi) {
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
}
#include <stddef.h>

static double corr_penalty(double c, double l) { return l * c * c; }

void paper_evolve(double *p, size_t n, double l) {
    for (size_t i = 0; i < n; i++) p[i] -= corr_penalty(p[i], l);
}

double slope_filter(const double *xs, const double *ys, size_t n) {
  if (n < 2) return 0.0;
  double sx = 0, sy = 0, sxy = 0, sx2 = 0;
  for (size_t i = 0; i < n; ++i) {
    sx += xs[i];
    sy += ys[i];
    sxy += xs[i] * ys[i];
    sx2 += xs[i] * xs[i];
  }
  double den = n * sx2 - sx * sx;
  if (den == 0) return 0.0;
  return (n * sxy - sx * sy) / den;
}
#include <stdint.h>

static int32_t regime_switch_penalty(uint32_t switches, uint32_t threshold) {
    if (switches <= threshold) return 0;
    return (int32_t)((switches - threshold) * 100);
}

int32_t evolve_fitness(int32_t base, uint32_t switches, uint32_t threshold) {
    return base - regime_switch_penalty(switches, threshold);
}
int paper_evolve_momentum_filter(int m) {
    static int persist = 0;
uint32_t genetic_tune(uint32_t pop, uint32_t fit) {
    if (fit > 50) return pop * 2;
    return pop / 2 + 1;
}

int evolve_step(uint32_t *pop, uint32_t fit) {
    *pop = genetic_tune(*pop, fit);
    return 0;
}

/* paper-only; no mainnet */
int stoch_crossover(double k, double d) {
	if (k > 80.0 && d < 80.0) return 1;
	if (k < 20.0 && d > 20.0) return -1;
	return 0;
}

    if (m > 0) persist = 1;
    else if (m < 0) persist = 0;
    return persist;
}
#include <stdint.h>

double mtf_corr_filter(double *tf1, double *tf2, size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += tf1[i] * tf2[i];
    }
    return sum / n;
}
