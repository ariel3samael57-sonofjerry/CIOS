#include <stdint.h>

static int test_bytecode_loop(void) {
    uint8_t opcodes[] = {0x00, 0x01, 0x02};
    for (size_t i = 0; i < 3; i++) {
        if (opcodes[i] > 0x02) return -1;
    }
    return 0;
}

int main(void) {
    return test_bytecode_loop();
}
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
