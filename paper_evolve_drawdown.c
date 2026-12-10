#include <stdint.h>

typedef struct {
    uint64_t max_dd_duration;
    uint64_t cur_dd_duration;
} dd_tracker;

static dd_tracker dd;

void paper_evolve_update_dd(int in_dd) {
    if (in_dd) {
        dd.cur_dd_duration++;
        if (dd.cur_dd_duration > dd.max_dd_duration)
            dd.max_dd_duration = dd.cur_dd_duration;
    } else {
        dd.cur_dd_duration = 0;
    }
}

uint64_t paper_evolve_get_max_dd_duration(void) { return dd.max_dd_duration; }
