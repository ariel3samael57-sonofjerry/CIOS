#include <stdint.h>

int skynet_bytecode_loop_test(void) {
    uint8_t bc[4] = {0x01, 0x02, 0x03, 0x00};
    int i = 0, sum = 0;
    while (bc[i] != 0) {
        sum += bc[i];
        i++;
    }
    return sum == 6 ? 0 : 1;
}
