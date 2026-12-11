#include <assert.h>
int main(void) {
    double price = 100.0;
    double slip = 0.01;
    double qty = 1.0;
    double exec = price * (1.0 + slip);
    assert(exec == 101.0);
    return 0;
}
