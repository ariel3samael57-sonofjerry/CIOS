#include <stdint.h>

double cios_fitness_weight(double freq, double profit) {
    if (freq < 0.0) freq = 0.0;
    if (profit < 0.0) profit = 0.0;
    return (0.7 * profit) - (0.3 * freq);
}

double cios_fitness(double ret, double dd) {
    if (dd < 0.0) dd = 0.0;
    return ret * (1.0 / (1.0 + dd));
}

double composite_fitness(double sharpe, double sortino) {
    if (sharpe <= 0.0 || sortino <= 0.0) return 0.0;
    return (sharpe * 0.6) + (sortino * 0.4);
}

double cios_fitness_weight(double sharpe, double profit) {
    if (sharpe < 0.0) sharpe = 0.0;
    if (profit < 0.0) profit = 0.0;
    return 0.7 * sharpe + 0.3 * profit;
}

typedef struct {
    uint32_t accuracy;
    uint32_t size;
    uint64_t latency_ns;
} metrics_t;

static inline uint32_t fitness(const metrics_t *m) {
    uint64_t penalty = m->latency_ns / 1000;
    if (penalty > 100000) penalty = 100000;
    uint64_t score = (uint64_t)m->accuracy * 1000 + m->size;
    if (score > penalty) score -= penalty;
    else score = 0;
    return (uint32_t)score;
}
double fitness(double ret[], int n, double max_dd) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += ret[i];
    double pen = max_dd > 0.0 ? max_dd * 0.5 : 0.0;
    return sum - pen;
}
