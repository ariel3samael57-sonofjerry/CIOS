#include <stdint.h>

int seal_dim_pass_numeric(const char *lit, uint32_t *dim) {
    if (!lit || !dim) return -1;
    *dim = 1; /* base scalar */
    while (*lit) { if (*lit == 'u' || *lit == 'i') (*dim)++; lit++; }
    return 0;
}
