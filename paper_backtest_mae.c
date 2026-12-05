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
