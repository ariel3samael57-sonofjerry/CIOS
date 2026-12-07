#include <stdint.h>

double simulate_partial_fill(double size, double fill_pct) {
    if (fill_pct < 0.0) fill_pct = 0.0;
    if (fill_pct > 1.0) fill_pct = 1.0;
    return size * fill_pct;
}
