#include <stdint.h>

static void matmul(int32_t *a, int32_t *b, int32_t *c, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            int32_t s = 0;
            for (int k = 0; k < n; k++)
                s += a[i*n+k] * b[k*n+j];
            c[i*n+j] = s;
        }
}

int main(void) {
    int32_t a[4] = {1,2,3,4}, b[4] = {5,6,7,8}, c[4];
    matmul(a, b, c, 2);
    return c[0] != 19;
}
