#include <stdint.h>
static void la_stress(void) {
    int32_t a[4][4] = {{1}};
    int32_t b[4][4] = {{2}};
    int32_t c[4][4] = {{0}};
    for (int i=0; i<4; i++) for (int j=0; j<4; j++) for (int k=0; k<4; k++) c[i][j] += a[i][k]*b[k][j];
}
