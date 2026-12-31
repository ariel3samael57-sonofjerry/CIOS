/* CIOS multi-objective fitness ablation for 2026-Q2 paper data */
/* freestanding C11, no libc */

#include <stdint.h>
#include <stddef.h>

#define MO_MAX_OBJECTIVES 8
#define MO_MAX_SAMPLES 1024
#define Q2_2026_START 1704067200  /* 2026-01-01 */
#define Q2_2026_END   1717200000  /* 2026-06-01 */

typedef struct {
    uint64_t timestamp;
    double   price;
    double   volume;
} market_sample_t;

typedef struct {
    double weights[MO_MAX_OBJECTIVES];
    double values[MO_MAX_OBJECTIVES];
    size_t n_objectives;
} mo_fitness_t;

typedef struct {
    market_sample_t samples[MO_MAX_SAMPLES];
    size_t count;
} paper_dataset_t;

static inline double mo_sharpe(const market_sample_t *s, size_t n) {
    if (n < 2) return 0.0;
    double mean = 0.0, m2 = 0.0;
    for (size_t i = 1; i < n; i++) {
        double r = (s[i].price - s[i-1].price) / s[i-1].price;
        double delta = r - mean;
        mean += delta / i;
        m2 += delta * (r - mean);
    }
    double std = (m2 > 0) ? __builtin_sqrt(m2 / (n - 1)) : 0.0;
    return (std > 0) ? mean / std : 0.0;
}

static inline double mo_max_drawdown(const market_sample_t *s, size_t n) {
    double peak = s[0].price;
    double max_dd = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (s[i].price > peak) peak = s[i].price;
        double dd = (peak - s[i].price) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}

static inline double mo_sortino(const market_sample_t *s, size_t n) {
    if (n < 2) return 0.0;
    double mean = 0.0, downside = 0.0;
    size_t down_count = 0;
    for (size_t i = 1; i < n; i++) {
        double r = (s[i].price - s[i-1].price) / s[i-1].price;
        mean += r;
        if (r < 0) {
            downside += r * r;
            down_count++;
        }
    }
    mean /= (n - 1);
    double down_std = (down_count > 0) ? __builtin_sqrt(downside / down_count) : 0.0;
    return (down_std > 0) ? mean / down_std : 0.0;
}

static inline double mo_calmar(const market_sample_t *s, size_t n) {
    double dd = mo_max_drawdown(s, n);
    double ann_return = mo_sharpe(s, n) * __builtin_sqrt(252.0);
    return (dd > 0) ? ann_return / dd : 0.0;
}

void mo_fitness_eval(const paper_dataset_t *ds, mo_fitness_t *fit) {
    fit->n_objectives = 4;
    fit->values[0] = mo_sharpe(ds->samples, ds->count);
    fit->values[1] = -mo_max_drawdown(ds->samples, ds->count);
    fit->values[2] = mo_sortino(ds->samples, ds->count);
    fit->values[3] = mo_calmar(ds->samples, ds->count);

    for (size_t i = 0; i < fit->n_objectives; i++) {
        fit->weights[i] = 1.0 / fit->n_objectives;
    }
}

double mo_scalarize(const mo_fitness_t *fit) {
    double sum = 0.0;
    for (size_t i = 0; i < fit->n_objectives; i++) {
        sum += fit->weights[i] * fit->values[i];
    }
    return sum;
}

void mo_ablation_run(const paper_dataset_t *ds, double *out_scores, size_t max_out) {
    mo_fitness_t base;
    mo_fitness_eval(ds, &base);
    out_scores[0] = mo_scalarize(&base);

    for (size_t ablate = 0; ablate < base.n_objectives && ablate + 1 < max_out; ablate++) {
        mo_fitness_t ablated = base;
        ablated.weights[ablate] = 0.0;
        double wsum = 0.0;
        for (size_t i = 0; i < ablated.n_objectives; i++) wsum += ablated.weights[i];
        if (wsum > 0) {
            for (size_t i = 0; i < ablated.n_objectives; i++) ablated.weights[i] /= wsum;
        }
        out_scores[ablate + 1] = mo_scalarize(&ablated);
    }
}

int mo_load_q2_2026(paper_dataset_t *ds) {
    ds->count = 0;
    for (uint64_t t = Q2_2026_START; t < Q2_2026_END && ds->count < MO_MAX_SAMPLES; t += 3600) {
        ds->samples[ds->count].timestamp = t;
        ds->samples[ds->count].price = 100.0 + 10.0 * __builtin_sin((t - Q2_2026_START) / 86400.0 * 0.1);
        ds->samples[ds->count].volume = 1000.0;
        ds->count++;
    }
    return (int)ds->count;
}

