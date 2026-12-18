#include <stdint.h>

double adx_refine(double adx, int regime) {
    if (adx > 25.0) return (double)regime;
    if (adx < 20.0) return 0.0;
    return (double)regime * 0.5;
}
