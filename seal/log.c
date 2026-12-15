#include <stddef.h>

void seal_log_run(const char *run_id, const char *msg) {
    if (!run_id || !msg) return;
    /* basic experiment run logging primitive */
    (void)run_id;
    (void)msg;
}
void seal_log(const char *msg) {
    (void)msg;
}
