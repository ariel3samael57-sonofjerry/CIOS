#include <stdbool.h>

static unsigned char bc[] = {0x01,0x02,0x00};

bool test_skynet_bytecode_loop(void) {
    int pc = 0;
    int steps = 0;
    while (bc[pc] != 0 && steps < 8) {
        pc += (bc[pc] & 0x0f) ? 1 : 2;
        steps++;
    }
    return steps == 2 && pc == 2;
}
