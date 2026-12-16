typedef struct { double sum; int n; } fold_stats_t;
static inline void fold_collect(double v, fold_stats_t *s) { s->sum += v; s->n++; }
static inline double fold_mean(const fold_stats_t *s) { return s->n ? s->sum / s->n : 0.0; }
