#include <stdint.h>
#include <stddef.h>

typedef struct {
    double mu;
    double sigma;
    double s0;
    uint32_t n;
    uint64_t seed;
} mc_config_t;

typedef struct {
    double min;
    double max;
    double mean;
    double var;
    uint32_t n;
} mc_result_t;

static uint64_t xorshift64(uint64_t *s) {
    uint64_t x = *s;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    *s = x;
    return x;
}

static double box_muller(uint64_t *s) {
    double u1 = (double)(xorshift64(s) % 1000000) / 1000000.0;
    if (u1 < 1e-12) u1 = 1e-12;
    double u2 = (double)(xorshift64(s) % 1000000) / 1000000.0;
    return sqrt(-2.0 * log(u1)) * cos(2.0 * M_PI * u2);
}

mc_result_t mc_run(const mc_config_t *cfg) {
    mc_result_t r = {0};
    uint64_t s = cfg->seed;
    double sum = 0.0, sum2 = 0.0;
    for (uint32_t i = 0; i < cfg->n; i++) {
        double z = box_muller(&s);
        double st = cfg->s0 * exp(cfg->mu + cfg->sigma * z);
        if (i == 0 || st < r.min) r.min = st;
        if (i == 0 || st > r.max) r.max = st;
        sum += st;
        sum2 += st * st;
    }
    r.n = cfg->n;
    r.mean = sum / (double)cfg->n;
    r.var = (sum2 / (double)cfg->n) - (r.mean * r.mean);
    return r;
}
