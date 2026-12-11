#include <math.h>
static double kelly_approx(double p, double b) {
    if (b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
int paper_position_sizing_test(void) {
    return kelly_approx(0.6, 1.5) > 0.0 ? 0 : 1;
}
#include <stdint.h>

double simulate_partial_fill(double size, double fill_pct) {
    if (fill_pct < 0.0) fill_pct = 0.0;
    if (fill_pct > 1.0) fill_pct = 1.0;
    return size * fill_pct;
}
