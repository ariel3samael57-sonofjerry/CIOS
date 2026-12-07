#include <stdbool.h>

enum job_state { DONE, FAILED, OTHER };

bool is_superseded_close(const char *comment) {
    return comment && strstr(comment, "superseded");
}

enum job_state recheck_job(enum job_state current, bool pr_closed, const char *close_reason) {
    if (current == DONE) return DONE;
    if (pr_closed && is_superseded_close(close_reason)) return DONE;
    if (pr_closed) return FAILED;
    return current;
}
