#include <stdint.h>
#include <stddef.h>

void krakenbot_equity_plot(const uint64_t *bal, size_t n, uint8_t *out) {
  if (!bal || !out || n < 2) return;
  uint64_t minv = bal[0], maxv = bal[0];
  for (size_t i = 1; i < n; i++) {
    if (bal[i] < minv) minv = bal[i];
    if (bal[i] > maxv) maxv = bal[i];
  }
  uint64_t range = maxv - minv ? maxv - minv : 1;
  for (size_t i = 0; i < n; i++) {
    out[i] = (uint8_t)(((bal[i] - minv) * 255) / range);
  }
}
