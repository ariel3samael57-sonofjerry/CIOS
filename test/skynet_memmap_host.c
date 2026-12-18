#include <stdio.h>
int main(void) {
    unsigned long base = 0x100000;
    unsigned long size = 0x200000;
    if (size == 0) return 1;
    printf("skynet map: base=%lx size=%lx\n", base, size);
    return 0;
}
#include <assert.h>
int main(void) {
  unsigned long base = 0x1000;
  unsigned long size = 0x2000;
  assert((base + size) > base);
  return 0;
}
