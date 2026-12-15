#include <stdint.h>
static int det_test(void) {
    int m[2][2] = {{4,3},{2,1}};
    int d = m[0][0]*m[1][1] - m[0][1]*m[1][0];
    return d ==  -2 ? 0 : 1;
}
