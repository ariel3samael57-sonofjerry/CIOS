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
