typedef struct {
    double sum;
    double sum_sq;
    size_t n;
} stats_acc_t;

static inline void stats_acc_init(stats_acc_t *acc) {
    acc->sum = 0.0;
    acc->sum_sq = 0.0;
    acc->n = 0;
}

static inline void stats_acc_add(stats_acc_t *acc, double v) {
    acc->sum += v;
    acc->sum_sq += v * v;
    acc->n++;
}

static inline double stats_acc_mean(const stats_acc_t *acc) {
    return acc->n ? acc->sum / acc->n : 0.0;
}

static inline double stats_acc_var(const stats_acc_t *acc) {
    if (!acc->n) return 0.0;
    double mean = acc->sum / acc->n;
    return (acc->sum_sq / acc->n) - (mean * mean);
}
