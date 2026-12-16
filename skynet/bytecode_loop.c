#include "skynet.h"

int skynet_bytecode_loop(uint8_t *bc, size_t len) {
    size_t pc = 0;
    while (pc < len) {
        uint8_t op = bc[pc++];
        if (op == 0) break;
        /* execute op */
    }
    return 0;
}
#include <stddef.h>
#include <stdint.h>

static int dispatch(uint8_t op) {
  return (op == 0) ? 0 : 1;
}

int skynet_bytecode_loop(const uint8_t *bc, size_t len) {
  size_t pc = 0;
  while (pc < len) {
    uint8_t op = bc[pc++];
    if (dispatch(op) == 0) break;
  }
  return 0;
}

int main(void) {
  uint8_t code[] = {1, 2, 0};
  return skynet_bytecode_loop(code, 3);
}
