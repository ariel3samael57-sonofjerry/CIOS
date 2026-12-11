#include <stdint.h>
int triple_barrier(const int32_t *rets, int n, int32_t up, int32_t dn, int t) {
  int i; for (i=0; i<n && i<t; i++) {
    if (rets[i] >= up) return 1;
    if (rets[i] <= dn) return -1;
  }
  return 0;
}
