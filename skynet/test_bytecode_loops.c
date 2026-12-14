#include "skynet.h"
int test_loop_edges(void) {
  uint8_t bc[] = {OP_LOOP, 0, OP_END};
  return skynet_exec(bc, sizeof bc) == 0;
}
