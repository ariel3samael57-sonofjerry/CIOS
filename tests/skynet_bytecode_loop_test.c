#include <stdint.h>

int test_bytecode_loop(void) {
    uint8_t bc[] = {0x01, 0x02, 0xFF};
    for (int i = 0; i < 3; i++) {
        if (bc[i] == 0xFF) break;
    }
    return 0;
}

int main(void) { return test_bytecode_loop(); }
#include <stdbool.h>

static bool skynet_bytecode_loop_test(void) {
    /* skeleton: loop over 0-byte program */
    unsigned char prog[] = {0};
    (void)prog;
    return true;
}

int main(void) {
    return skynet_bytecode_loop_test() ? 0 : 1;
}
