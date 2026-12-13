#include <stdint.h>
static int grid_sweep(uint32_t* params, int n) {
  for (int i = 0; i < n; i++) {
    for (int j = 0; j < 8; j++) {
      uint32_t p = params[i] + (j * 5);
      if (p > 100) break;
    }
  }
  return 0;
}
