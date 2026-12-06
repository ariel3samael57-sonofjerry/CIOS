#include <stdint.h>

static uint64_t max_dd_dur;

uint64_t paper_max_dd_duration(void) {
    return max_dd_dur;
}

void paper_update_dd(uint64_t dur) {
    if (dur > max_dd_dur) max_dd_dur = dur;
}
