#include <stdint.h>

int session_filter_match(uint64_t sid, uint64_t mask, uint64_t want) {
    if ((sid & mask) == want) {
        return 1;
    }
    return 0;
}

uint64_t session_filter_apply(uint64_t *sids, uint64_t n, uint64_t mask, uint64_t want) {
    uint64_t cnt = 0;
    for (uint64_t i = 0; i < n; i++) {
        cnt += session_filter_match(sids[i], mask, want);
    }
    return cnt;
}
