#include <stddef.h>

typedef struct {
    double sum_pv;
    double sum_v;
    size_t count;
    size_t window;
} vwap_state;

static inline double vwap_update(vwap_state *s, double price, double vol) {
    if (vol <= 0.0) return s->sum_v > 0.0 ? s->sum_pv / s->sum_v : 0.0;
    s->sum_pv += price * vol;
    s->sum_v += vol;
    if (++s->count > s->window && s->window > 0) {
        /* simple decay for paper */
        s->sum_pv *= 0.9;
        s->sum_v *= 0.9;
        s->count = s->window;
    }
    return s->sum_v > 0.0 ? s->sum_pv / s->sum_v : 0.0;
}
#include <stdint.h>
static inline uint64_t vwap_filter(uint64_t *p, uint64_t *v, size_t n) {
    uint64_t num=0, den=0;
    for(size_t i=0;i<n;i++){num+=p[i]*v[i];den+=v[i];}
    return den?num/den:0;
}
#include <stddef.h>

double cios_paper_vwap(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}
