#include <assert.h>
static double fee(double p, double r) { return p * r; }
int main(void) {
    assert(fee(100.0, 0.001) == 0.1);
    assert(fee(0.0, 0.26) == 0.0);
    return 0;
}
