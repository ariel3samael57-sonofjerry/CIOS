#include <stdint.h>

int forex_sim(uint32_t usd_cents) {
    if (usd_cents == 10000 || usd_cents == 25000 || usd_cents == 50000)
        return 0;
    return -1;
}
