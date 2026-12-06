static uint64_t pr_hold_reset = 0;
static int pr_hold_logged = 0;

int pr_hold_should_skip(uint64_t now) {
    if (now < pr_hold_reset) {
        return 1;
    }
    pr_hold_logged = 0;
    return 0;
}

void pr_hold_on_403(uint64_t reset_time, uint64_t jitter) {
    pr_hold_reset = reset_time + jitter;
    if (!pr_hold_logged) {
        pr_hold_logged = 1;
        /* log once */
    }
}
