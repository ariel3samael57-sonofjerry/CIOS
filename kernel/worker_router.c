// SPDX-License-Identifier: MIT
// Worker routing: local-first for easy jobs, remote fallback.
// Counts local vs remote attempts and successes.

typedef unsigned int uint32_t;
typedef int bool;
#define true 1
#define false 0

// Job difficulty: 0 = easy, 1 = hard
typedef struct {
    uint32_t id;
    uint32_t difficulty; // 0 easy, 1 hard
} job_t;

// Forward declarations of processing backends.
extern bool smollm2_process(const job_t *j);   // local lightweight model
extern bool remote_backend_process(const job_t *j); // remote heavy backend
extern void board_report(uint32_t local_total, uint32_t local_success,
                         uint32_t remote_total, uint32_t remote_success);

static uint32_t local_total = 0;
static uint32_t local_success = 0;
static uint32_t remote_total = 0;
static uint32_t remote_success = 0;

// Route a single job according to difficulty and outcome.
void route_job(const job_t *j) {
    // Easy jobs try local first.
    if (j->difficulty == 0) {
        local_total++;
        if (smollm2_process(j)) {
            local_success++;
            return;
        }
        // Local failed, fall back to remote.
        remote_total++;
        if (remote_backend_process(j)) {
            remote_success++;
        }
        return;
    }
    // Hard jobs go directly to remote.
    remote_total++;
    if (remote_backend_process(j)) {
        remote_success++;
    }
}

// Periodically called to report statistics on the board.
void report_routing_stats(void) {
    board_report(local_total, local_success, remote_total, remote_success);
}

