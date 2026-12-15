#include <assert.h>
static double kelly_frac(double p, double q, double b) { return p - q / b; }
int main(void) {
    assert(kelly_frac(0.6, 0.4, 1.0) == 0.2);
    assert(kelly_frac(0.5, 0.5, 2.0) == 0.25);
    return 0;
}
