#include <stdbool.h>
static double sar_trail(double high, double low, double sar, double af, double ep) {
    if (high > ep) ep = high;
    sar = sar + af * (ep - sar);
    if (sar > low) sar = low;
    return sar;
}
int main(void) {
    double s = sar_trail(101.0, 99.0, 100.0, 0.02, 101.0);
    return (s > 100.0 && s < 101.0) ? 0 : 1;
}
