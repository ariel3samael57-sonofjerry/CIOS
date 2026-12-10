#include <stdint.h>

static int skynet_fp_test(void) {
    volatile double a = 0.1;
    volatile double b = 0.2;
    volatile double c = a + b;
    volatile double d = 0.3;
    return (c == d) ? 0 : 1;
}

int main(void) {
    return skynet_fp_test();
}
