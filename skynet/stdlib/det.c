#include <stdint.h>
static int32_t det2(int32_t m[2][2]) { return m[0][0]*m[1][1] - m[0][1]*m[1][0]; }
int32_t skynet_det(int32_t *m, int n) {
  if (n == 2) return det2((int32_t(*)[2])m);
  return 0;
}
int main(void) {
  int32_t m[4] = {1,2,3,4};
  return skynet_det(m,2) != -2;
}
