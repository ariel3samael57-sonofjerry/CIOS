#include <stdint.h>
static uint64_t last_hash;
void colab_snapshot(uint64_t state_hash) {
  if (state_hash == last_hash) return;
  last_hash = state_hash;
  rotate_snapshots(3);
  write_snapshot();
}
