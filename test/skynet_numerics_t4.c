#include <stdint.h>
bool skynet_numerics_t4_edge(void) {
  int64_t a = INT64_MAX;
  int64_t b = 1;
  return (a + b < 0);
}
