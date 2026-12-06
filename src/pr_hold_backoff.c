#include <stdint.h>

struct rate_limit {
    uint64_t reset_time;
    uint32_t min_interval;
    uint32_t budget;
};

static struct rate_limit rl = {0};

int pr_hold_on_403(uint64_t now, uint64_t reset, uint32_t interval) {
    if (reset > now) {
        rl.reset_time = reset;
        rl.min_interval = interval;
        rl.budget = 1;
        return 0;
    }
    return -1;
}

int pr_hold_should_check(uint64_t now) {
    if (now < rl.reset_time) return 0;
    if (rl.budget == 0) return 0;
    rl.budget--;
    return 1;
}
