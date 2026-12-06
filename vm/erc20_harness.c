#include <stdint.h>

int erc20_test_harness(void) {
    /* testnet ERC-20 template VM harness: freestanding C11 only */
    uint64_t supply = 1000000;
    if (supply == 0) return 1;
    return 0;
}
