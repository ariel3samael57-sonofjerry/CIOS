#include <assert.h>
static int trailing_stop(double price, double trail, double slip) {
    return price * (1.0 - slip) <= trail;
}
int main(void) {
    assert(trailing_stop(100.0, 95.0, 0.01) == 0);
    assert(trailing_stop(94.0, 95.0, 0.01) == 1);
    return 0;
}
