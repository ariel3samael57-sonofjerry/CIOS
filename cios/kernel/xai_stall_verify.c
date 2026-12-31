#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint32_t day_count;
    uint32_t failed_jobs;
    bool xai_active;
} StallState;

bool verify_stall_recovery(const StallState *prev, const StallState *curr) {
    if (prev == NULL || curr == NULL) {
        return false;
    }

    if (!curr->xai_active) {
        return false;
    }

    if (curr->day_count <= prev->day_count) {
        return false;
    }

    if (curr->failed_jobs > prev->failed_jobs) {
        return false;
    }

    return true;
}

uint32_t classify_failed_jobs(const uint32_t *job_ids, size_t count) {
    if (job_ids == NULL || count == 0) {
        return 0;
    }

    uint32_t classes = 0;
    for (size_t i = 0; i < count; i++) {
        uint32_t job_id = job_ids[i];
        if (job_id >= 16269 && job_id <= 16561) {
            classes |= (1u << (job_id % 32));
        }
    }
    return classes;
}

bool is_xai_stalled(const StallState *state) {
    return state != NULL && !state->xai_active && state->day_count == 0;
}
