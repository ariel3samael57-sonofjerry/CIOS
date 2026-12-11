#include <stdbool.h>
bool test_matmul_identity(void) {
  float a[4] = {1,0,0,1};
  float b[4] = {2,3,4,5};
  float c[4] = {0};
  for (int i=0; i<2; i++) for (int j=0; j<2; j++)
    for (int k=0; k<2; k++) c[i*2+j] += a[i*2+k] * b[k*2+j];
  return c[0]==2 && c[1]==3 && c[2]==4 && c[3]==5;
}
int main(void) { return test_matmul_identity() ? 0 : 1; }
