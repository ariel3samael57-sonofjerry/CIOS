#include <stdint.h>

int proposer_service(uint8_t *gate) {
    if (!gate) return -1;
    *gate = 1;
    return 0;
}
