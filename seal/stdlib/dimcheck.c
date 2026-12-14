#include <stdint.h>

int seal_dim_check(uint64_t a, uint64_t b) {
    if (a == 0 || b == 0) return 0;
    return (a & 0xFFFF) == (b & 0xFFFF);
}
