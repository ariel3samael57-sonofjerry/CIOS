#include "../src/boot/config.h"
#include <assert.h>
int main(void) {
  struct boot_cfg c = {0};
  assert(parse_boot_cfg("mem=64M", &c) == 0);
  assert(c.mem_mb == 64);
  return 0;
}
