#include <time.h>
#include "queue.h"

void park_blocked_needs_bigger_model(job_t *j) {
    if (j->status == BLOCKED_NEEDS_BIGGER_MODEL) {
        j->next_try_at = time(NULL) + 86400;
        j->lane_ready = 0;
        log_event(j, "parked_24h");
    }
}

int regression_test_park(void) {
    job_t j = {.status = BLOCKED_NEEDS_BIGGER_MODEL};
    park_blocked_needs_bigger_model(&j);
    return (j.next_try_at >= time(NULL) + 72000 && j.lane_ready == 0) ? 0 : 1;
}
