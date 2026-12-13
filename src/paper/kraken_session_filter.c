#include <stdint.h>
static inline int is_london_ny_overlap(uint64_t ts) {
  uint64_t hour = (ts / 3600) % 24;
  return (hour >= 13 && hour < 17);
}
