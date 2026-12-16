#include <assert.h>
int main(void) {
  unsigned long base = 0x1000;
  unsigned long size = 0x2000;
  assert((base + size) > base);
  return 0;
}
