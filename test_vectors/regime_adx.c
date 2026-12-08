#include <stdint.h>
int regime_adx_paper(double adx, double thresh) {
    if (adx > thresh) return 1; /* trend */
    return 0; /* range */
}
