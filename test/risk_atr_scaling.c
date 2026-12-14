#include <stdint.h>
static int scale_pos(uint32_t atr, uint32_t band) { return (atr > band) ? 50 : 100; }
int main(void) {
  if (scale_pos(10, 5) != 50) return 1;
  if (scale_pos(3, 5) != 100) return 1;
  return 0;
}
