#include <stdint.h>
static double vwap_dev(double vwap, double price) {
    if (vwap == 0.0) return 0.0;
    return (price - vwap) / vwap;
}
/* paper krakenbot report: VWAP deviation metric only */
