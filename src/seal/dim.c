#include <stdint.h>

static int dim_match(const char *lit, uint64_t want) {
    uint64_t got = 0;
    for (int i = 0; lit[i]; i++) {
        if (lit[i] == 'm') got |= 1ULL<<0;
        if (lit[i] == 's') got |= 1ULL<<1;
        if (lit[i] == 'k') got |= 1ULL<<2;
    }
    return got == want;
}

int seal_dim_check(const char *lit) {
    if (!lit) return 0;
    if (dim_match(lit, 0x7)) return 1;
    return 0;
}
