#include <stdint.h>
static double sar_step(double high, double low, double sar, double af, int is_long) {
    double next = sar + af * (is_long ? (high - sar) : (sar - low));
    if (is_long && next > low) next = low;
    if (!is_long && next < high) next = high;
    return next;
}
double cios_paper_sar_trail(double *pos, double high, double low, double af) {
    if (!pos) return 0.0;
    int is_long = *pos > 0.0;
    double sar = sar_step(high, low, *pos, af, is_long);
    *pos = sar;
    return sar;
}
