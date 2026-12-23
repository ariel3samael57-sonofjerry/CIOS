#include <stdint.h>
#include <stddef.h>

#define MC_PATHS 1000
#define MC_STEPS 252

static uint64_t mc_seed = 0x9e3779b97f4a7c15ULL;

static inline uint64_t mc_next(void) {
    mc_seed ^= mc_seed >> 12;
    mc_seed ^= mc_seed << 25;
    mc_seed ^= mc_seed >> 27;
    return mc_seed * 0x2545F4914F6CDD1DULL;
}

static inline double mc_uniform(void) {
    return (double)(mc_next() >> 11) * (1.0 / 9007199254740992.0);
}

static inline double mc_normal(void) {
    double u1 = mc_uniform();
    double u2 = mc_uniform();
    return __builtin_sqrt(-2.0 * __builtin_log(u1)) * __builtin_cos(2.0 * 3.14159265358979323846 * u2);
}

void monte_carlo_drawdown(double drift, double vol, double *out_quantiles, size_t n_quantiles) {
    double max_dd[MC_PATHS];

    for (size_t p = 0; p < MC_PATHS; p++) {
        double price = 1.0;
        double peak = 1.0;
        double max_drawdown = 0.0;

        for (size_t s = 0; s < MC_STEPS; s++) {
            double shock = drift / MC_STEPS + vol * mc_normal() / __builtin_sqrt(MC_STEPS);
            price *= 1.0 + shock;

            if (price > peak) {
                peak = price;
            }
            double dd = (peak - price) / peak;
            if (dd > max_drawdown) {
                max_drawdown = dd;
            }
        }
        max_dd[p] = max_drawdown;
    }

    for (size_t i = 0; i < n_quantiles; i++) {
        double q = (double)(i + 1) / (double)(n_quantiles + 1);
        size_t idx = (size_t)(q * MC_PATHS);
        if (idx >= MC_PATHS) idx = MC_PATHS - 1;

        for (size_t a = 0; a < MC_PATHS - 1; a++) {
            for (size_t b = a + 1; b < MC_PATHS; b++) {
                if (max_dd[a] > max_dd[b]) {
                    double tmp = max_dd[a];
                    max_dd[a] = max_dd[b];
                    max_dd[b] = tmp;
                }
            }
        }
        out_quantiles[i] = max_dd[idx];
    }
}

void monte_carlo_drawdown_stats(double drift, double vol, double *mean_dd, double *median_dd, double *var95_dd) {
    double quantiles[9];
    monte_carlo_drawdown(drift, vol, quantiles, 9);

    double sum = 0.0;
    for (size_t i = 0; i < MC_PATHS; i++) {
        double price = 1.0;
        double peak = 1.0;
        double max_drawdown = 0.0;
        for (size_t s = 0; s < MC_STEPS; s++) {
            double shock = drift / MC_STEPS + vol * mc_normal() / __builtin_sqrt(MC_STEPS);
            price *= 1.0 + shock;
            if (price > peak) peak = price;
            double dd = (peak - price) / peak;
            if (dd > max_drawdown) max_drawdown = dd;
        }
        sum += max_drawdown;
    }
    *mean_dd = sum / MC_PATHS;
    *median_dd = quantiles[4];
    *var95_dd = quantiles[8];
}

