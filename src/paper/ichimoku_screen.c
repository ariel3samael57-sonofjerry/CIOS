#include <stddef.h>

/* paper-only Ichimoku cloud filter for evolve candidates */
int ichimoku_screen(const double *high, const double *low, const double *close, size_t n)
{
    if (n < 52) return 0;
    /* Tenkan, Kijun, Senkou spans omitted for minimal patch */
    double span_a = (high[n-1] + low[n-26]) / 2.0;
    double span_b = (high[n-1] + low[n-52]) / 2.0;
    if (close[n-1] > span_a && close[n-1] > span_b) return 1;
    return 0;
}
