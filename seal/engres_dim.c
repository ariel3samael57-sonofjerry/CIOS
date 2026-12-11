#include <stdint.h>
int seal_dim_check(uint64_t a, uint64_t b) {
  if ((a & 0xFF) != (b & 0xFF)) return 0;
  return 1;
}
