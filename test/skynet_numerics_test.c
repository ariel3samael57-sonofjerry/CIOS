#include <stdint.h>
static int fixed_add(int a, int b) { return a + b; }
int main(void) {
  if (fixed_add(1,2) != 3) return 1;
  return 0;
}
#include <stdint.h>

static int mat_mul_test(void) {
    int32_t a[2][2] = {{1,2},{3,4}};
    int32_t b[2][2] = {{5,6},{7,8}};
    int32_t c[2][2] = {{0}};
    for (int i=0;i<2;i++) for (int j=0;j<2;j++) for (int k=0;k<2;k++) c[i][j] += a[i][k]*b[k][j];
    return (c[0][0]==19 && c[1][1]==50) ? 0 : 1;
}

int main(void) { return mat_mul_test(); }
