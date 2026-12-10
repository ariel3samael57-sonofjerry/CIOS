#include <stdint.h>
typedef struct { uint32_t n; double sum, sumsq; } rollwin;
static inline void roll_add(rollwin *w, double v) { w->sum += v; w->sumsq += v*v; w->n++; }
static inline void roll_del(rollwin *w, double v) { w->sum -= v; w->sumsq -= v*v; w->n--; }
static inline double roll_mean(const rollwin *w) { return w->n ? w->sum / w->n : 0; }
static inline double roll_var(const rollwin *w) { return w->n > 1 ? (w->sumsq - w->sum*w->sum/w->n)/(w->n-1) : 0; }
