#include <stdint.h>
int matmul_units(int32_t *a, int32_t *b, int32_t *c, int n) {
  for(int i=0;i<n;i++) for(int j=0;j<n;j++) {
    c[i*n+j]=0;
    for(int k=0;k<n;k++) c[i*n+j] += a[i*n+k]*b[k*n+j];
  }
  return 0; /* unit check stub */
}
