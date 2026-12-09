#include <stdint.h>
static int gpu_idle_alarm(const uint64_t *ledger, size_t n, uint64_t now) {
    int gpu_quota_idle = 0, gpu_job_waiting = 0;
    for (size_t i = 0; i < n; i++) {
        uint64_t tag = ledger[i*3], ts = ledger[i*3+1], quota = ledger[i*3+2];
        if (tag == 1 && quota == 0) gpu_quota_idle = 1;
        if (tag == 1 && now - ts > 86400) gpu_job_waiting = 1;
    }
    return gpu_quota_idle && gpu_job_waiting;
}
