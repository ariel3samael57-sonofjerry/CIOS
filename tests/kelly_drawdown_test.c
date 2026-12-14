#include <stdbool.h>
static double kelly_frac(double p, double q, double b, double dd_cap) {
    double f = p - (q / b);
    return f > dd_cap ? dd_cap : f;
}
int main(void) {
    if (kelly_frac(0.6, 0.4, 1.0, 0.25) != 0.2) return 1;
    if (kelly_frac(0.6, 0.4, 1.0, 0.1) != 0.1) return 1;
    return 0;
}
