#include <stdint.h>
#include <stdbool.h>

bool paper_kraken_asian_euro_overlap(uint64_t utc_hour) {
  return (utc_hour >= 7) && (utc_hour < 8);
}
#include <stdint.h>

static uint32_t tod_session(uint32_t hour) {
    if (hour < 8) return 0;
    if (hour < 16) return 1;
    return 2;
}

int paper_kraken_filter(uint32_t ts, uint32_t sess_mask) {
    uint32_t h = (ts / 3600) % 24;
    uint32_t s = tod_session(h);
    return (sess_mask & (1u << s)) != 0;
}
