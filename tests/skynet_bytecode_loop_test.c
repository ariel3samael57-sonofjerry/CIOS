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
