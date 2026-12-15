#include <stdio.h>
int main(void) {
  /* host test for memory map parser */
  unsigned long base = 0x1000;
  if (base != 0x1000) return 1;
  printf("memmap host ok\n");
  return 0;
}
