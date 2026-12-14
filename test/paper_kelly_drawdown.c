#include <assert.h>
static double kelly_dd(double p, double b, double cap) {
    double f = p - (1-p)/b;
    return f > cap ? cap : (f < 0 ? 0 : f);
}
int main(void) {
    assert(kelly_dd(0.6, 2.0, 0.25) == 0.2);
    assert(kelly_dd(0.9, 1.1, 0.25) == 0.25);
    assert(kelly_dd(0.4, 3.0, 0.25) == 0.0);
    return 0;
}
