#include <assert.h>
#include <stdint.h>

struct memmap_entry { uint64_t base, len; uint32_t type; };

int parse_memmap(const void *buf, size_t len, struct memmap_entry *out, size_t max);

int main(void) {
  uint8_t data[16] = {0};
  struct memmap_entry e[4];
  int n = parse_memmap(data, sizeof(data), e, 4);
  assert(n >= 0 && n <= 4);
  return 0;
}
