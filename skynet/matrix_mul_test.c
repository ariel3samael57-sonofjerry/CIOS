#include <stdint.h>
static void matmul(int32_t *c, const int32_t *a, const int32_t *b, int n) {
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
    matmul(c, a, b, 2);
    return c[0] != 19 || c[3] != 50;
}
#include <stdbool.h>

static void mat_mul(int n, const int *a, const int *b, int *c) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            int s = 0;
            for (int k = 0; k < n; k++)
                s += a[i*n+k] * b[k*n+j];
            c[i*n+j] = s;
        }
}

bool test_mat_mul_basic(void) {
    int a[4] = {1,2,3,4};
    int b[4] = {5,6,7,8};
    int c[4];
    mat_mul(2, a, b, c);
    return c[0]==19 && c[1]==22 && c[2]==43 && c[3]==50;
}

bool test_mat_mul_identity(void) {
    int i2[4] = {1,0,0,1};
    int m[4] = {9,8,7,6};
    int r[4];
    mat_mul(2, m, i2, r);
    return r[0]==9 && r[1]==8 && r[2]==7 && r[3]==6;
}
