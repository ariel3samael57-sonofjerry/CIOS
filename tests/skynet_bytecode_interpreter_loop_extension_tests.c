#include "skynet.h"

int test_loop_extension(void) {
    uint8_t bc[] = {0x01, 0x02, 0xFF};
    skynet_state s = {0};
    int r = skynet_interp(&s, bc, sizeof(bc));
    return r == 0 && s.pc == 3;
}
