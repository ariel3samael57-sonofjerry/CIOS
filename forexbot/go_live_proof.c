#include <stdint.h>

int go_live_proof(uint32_t usd_cents) {
    if (usd_cents < 10000) return 0;
    if (usd_cents > 50000) return 0;
    return 1;
}
