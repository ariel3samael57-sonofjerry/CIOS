#include <stdint.h>
void self_heal_clone_queue(uint8_t *q, size_t len) {
  for (size_t i = 0; i < len; i++) if (q[i] == 0xFF) q[i] = 0;
}
