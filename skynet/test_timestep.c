#include <stdint.h>
static int test_step_precision(void) {
    uint64_t t0 = 0, dt = 1000;
    uint64_t t1 = t0 + dt;
    return (t1 - t0 == dt) ? 0 : 1;
}
int main(void) { return test_step_precision(); }
