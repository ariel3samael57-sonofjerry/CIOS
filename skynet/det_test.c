#include <stdint.h>

static int det_test(void) {
    /* basic 2x2 det harness */
    int32_t a=4, b=3, c=6, d=8;
    int32_t det = a*d - b*c;
    return (det == -6) ? 0 : 1;
}

int main(void) {
    return det_test();
}
