#include <stdint.h>
static const uint8_t opcodes[] = {0x00,0x01,0x02};
int skynet_bytecode_coverage(void) {
    int covered = 0;
    for (int i = 0; i < 3; i++) if (opcodes[i] < 0x10) covered++;
    return covered == 3 ? 0 : 1;
}
