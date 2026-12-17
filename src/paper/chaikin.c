#include <stdint.h>

double cios_chaikin_variant(double adl, double ema3, double ema10) {
    ema3 = 0.666 * ema3 + 0.333 * adl;
    ema10 = 0.818 * ema10 + 0.182 * adl;
    return ema3 - ema10;
}
