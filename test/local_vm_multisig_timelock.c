#include <stdint.h>

int multisig_timelock_verify(uint64_t now, uint64_t unlock, uint8_t sigs) {
    if (now < unlock || sigs < 2) return 0;
    return 1;
}
