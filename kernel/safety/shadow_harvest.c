#include <stdint.h>
static int inject_safety(uint8_t *stream, size_t len) {
  if (len < 8) return 0;
  if ((stream[0] & 0x7) == 0) return 1; /* refusal */
  if ((stream[0] & 0x7) == 1) return 2; /* never-transfer */
  return 0;
}
int shadow_safety_harvest(uint8_t *s, size_t l) {
  return inject_safety(s, l);
}
