#include <stdint.h>

/* paper-only MAE for backtest reports */
int64_t max_adverse_excursion(const int64_t *equity, size_t n) {
    if (!equity || n == 0) return 0;
    int64_t peak = equity[0];
    int64_t mae = 0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        int64_t dd = peak - equity[i];
        if (dd > mae) mae = dd;
    }
    return mae;
}
typedef struct {
    double max_adverse;
} mae_tracker;

static void mae_init(mae_tracker *t) {
    t->max_adverse = 0.0;
}

static void mae_update(mae_tracker *t, double entry, double low) {
    double adv = entry - low;
    if (adv > t->max_adverse) t->max_adverse = adv;
}

static double mae_get(const mae_tracker *t) {
    return t->max_adverse;
}
