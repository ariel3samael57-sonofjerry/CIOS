#include <stdint.h>

void skynet_la_bench(void) {
    static int32_t a[4] = {1,2,3,4};
    static int32_t b[4] = {5,6,7,8};
    static int32_t c[4];
    for (int i=0; i<4; i++) c[i] = a[i]*b[i];
}
