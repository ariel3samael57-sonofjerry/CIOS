#include <assert.h>
static int simulate_stop_loss(double price, double stop, double slip) {
    double exec = price * (1.0 - slip);
    return exec <= stop ? 1 : 0;
}
int main(void) {
    assert(simulate_stop_loss(100.0, 95.0, 0.01) == 1);
    assert(simulate_stop_loss(100.0, 98.0, 0.005) == 0);
    assert(simulate_stop_loss(50.0, 49.0, 0.02) == 1);
    return 0;
}
