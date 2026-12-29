#include <stdint.h>

static uint64_t backoff = 1;
static uint64_t last_ts = 0;

int gh_pacer_check(uint64_t now, int is_403_secondary) {
    if (is_403_secondary) {
        backoff = backoff * 2;
        if (backoff > 300) backoff = 300;
        last_ts = now;
        return 0;
    }
    if (now - last_ts < backoff) return 0;
    return 1;
}

void gh_pacer_reset(void) {
    backoff = 1;
}
