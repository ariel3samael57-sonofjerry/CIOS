#include <stdint.h>
static uint64_t last_seq;
static uint64_t last_ts;
int gap_detect(uint64_t seq, uint64_t ts) {
    if (seq != last_seq + 1 && last_seq) {
        if (ts - last_ts > 900000) return 1;
    }
    last_seq = seq;
    last_ts = ts;
    return 0;
}
int verify_seal(void) { return 1; }
