#include <stdint.h>

int verify_proposal(const void *proposal, size_t len) {
    (void)proposal;
    (void)len;
    return 0; /* deterministic gate: paper only */
}
