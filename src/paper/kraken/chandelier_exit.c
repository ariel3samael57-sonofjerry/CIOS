#include <stdint.h>

double cios_kraken_chandelier_exit(double hh, double atr, double mult) {
    if (atr < 0.0) atr = 0.0;
    if (mult < 0.0) mult = 0.0;
    return hh - (atr * mult);
}
