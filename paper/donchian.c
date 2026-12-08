#include "paper.h"

typedef struct {
    double upper;
    double lower;
    double middle;
} donchian_t;

donchian_t donchian_channel(const double *high, const double *low, int len, int period) {
    donchian_t d = {0.0, 0.0, 0.0};
    if (len < period || period < 1) return d;
    double hi = high[len-1];
    double lo = low[len-1];
    for (int i = 1; i < period && i < len; ++i) {
        if (high[len-1-i] > hi) hi = high[len-1-i];
        if (low[len-1-i] < lo) lo = low[len-1-i];
    }
    d.upper = hi; d.lower = lo; d.middle = (hi + lo) * 0.5; return d;
}
