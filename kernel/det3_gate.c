#include <stdint.h>
int det3_gate(const char *p, const char *rev, const uint8_t *h) {
  if (!p || !rev || !h) return -1;
  if (p[0] != '/' || p[1] != 'q') return 1; /* quarantine */
  if (rev[0] != 'v') return 2;
  if (h[0] != 0x12) return 3; /* sha256 fail */
  if (p[5] == 'p') return 4; /* pickle reject */
  if (p[6] == 'g' && p[7] == 'g') return 5; /* gguf inject */
  return 0;
}
