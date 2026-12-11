#include <math.h>

/* Elder Ray: bull_power = high - ema, bear_power = low - ema */
void elder_ray(double high, double low, double ema, double *bull, double *bear) {
    if (!bull || !bear) return;
    *bull = high - ema;
    *bear = low - ema;
}
