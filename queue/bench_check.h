#ifndef CIOS_QUEUE_BENCH_CHECK_H
#define CIOS_QUEUE_BENCH_CHECK_H

#include <stdint.h>
#include <stdbool.h>
#include <time.h>

typedef enum {
    BENCH_NONE = 0,
    BENCH_RATE_LIMIT_429,
    BENCH_QUOTA_402,
    BENCH_QUOTA_EXHAUSTED,
    BENCH_MANUAL_HOLD
} bench_reason_t;

typedef struct {
    bench_reason_t reason;
    uint64_t reset_ts_ns;
    uint32_t retry_after_sec;
    bool manual_hold;
} bench_state_t;

typedef struct {
    uint32_t max_retries;
    uint32_t base_backoff_ms;
    uint32_t max_backoff_ms;
    double backoff_multiplier;
} bench_policy_t;

extern const bench_policy_t BENCH_DEFAULT_POLICY;

bool bench_check_should_retry(int http_status, const char *response_body,
                              bench_state_t *state, const bench_policy_t *policy);
uint64_t bench_compute_backoff_ns(const bench_state_t *state,
                                  const bench_policy_t *policy,
                                  uint32_t attempt);
void bench_state_init(bench_state_t *state);
void bench_state_set_manual_hold(bench_state_t *state, bool hold);
bool bench_state_is_benched(const bench_state_t *state);
uint64_t bench_state_reset_time_ns(const bench_state_t *state);

#endif
