#include <stdint.h>
int skynet_memmap_test(void) {
  volatile uint64_t *p = (uint64_t*)0x1000;
  *p = 0xdeadbeef;
  return (*p == 0xdeadbeef) ? 0 : 1;
}
