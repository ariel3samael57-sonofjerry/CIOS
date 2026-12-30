#include "bench_check.h"
#include <string.h>
#include <stdlib.h>

const bench_policy_t BENCH_DEFAULT_POLICY = {
    .max_retries = 5,
    .base_backoff_ms = 1000,
    .max_backoff_ms = 60000,
    .backoff_multiplier = 2.0
};

static bool is_quota_exhausted(const char *body) {
    if (!body) return false;
    return strstr(body, "quota") && (strstr(body, "exhausted") || strstr(body, "exceeded"));
}

void bench_state_init(bench_state_t *state) {
    if (!state) return;
    state->reason = BENCH_NONE;
    state->reset_ts_ns = 0;
    state->retry_after_sec = 0;
    state->manual_hold = false;
}

void bench_state_set_manual_hold(bench_state_t *state, bool hold) {
    if (!state) return;
    state->manual_hold = hold;
    if (hold) {
        state->reason = BENCH_MANUAL_HOLD;
    } else if (state->reason == BENCH_MANUAL_HOLD) {
        state->reason = BENCH_NONE;
    }
}

bool bench_state_is_benched(const bench_state_t *state) {
    if (!state) return false;
    if (state->manual_hold) return true;
    if (state->reason == BENCH_NONE) return false;
    uint64_t now_ns = (uint64_t)time(NULL) * 1000000000ULL;
    return now_ns < state->reset_ts_ns;
}

uint64_t bench_state_reset_time_ns(const bench_state_t *state) {
    return state ? state->reset_ts_ns : 0;
}

bool bench_check_should_retry(int http_status, const char *response_body,
                              bench_state_t *state, const bench_policy_t *policy) {
    if (!state || !policy) return false;

    bench_reason_t new_reason = BENCH_NONE;
    uint32_t retry_after = 0;

    switch (http_status) {
        case 429:
            new_reason = BENCH_RATE_LIMIT_429;
            break;
        case 402:
            new_reason = BENCH_QUOTA_402;
            break;
        default:
            if (is_quota_exhausted(response_body)) {
                new_reason = BENCH_QUOTA_EXHAUSTED;
            }
            break;
    }

    if (new_reason == BENCH_NONE) {
        if (state->reason != BENCH_MANUAL_HOLD) {
            state->reason = BENCH_NONE;
            state->reset_ts_ns = 0;
        }
        return true;
    }

    if (state->manual_hold) {
        return false;
    }

    const char *retry_after_str = getenv("RETRY_AFTER");
    if (retry_after_str) {
        retry_after = (uint32_t)strtoul(retry_after_str, NULL, 10);
    }

    uint64_t now_ns = (uint64_t)time(NULL) * 1000000000ULL;
    uint64_t backoff_ns = (uint64_t)retry_after * 1000000000ULL;
    if (backoff_ns == 0) {
        backoff_ns = (uint64_t)policy->base_backoff_ms * 1000000ULL;
    }

    state->reason = new_reason;
    state->retry_after_sec = retry_after;
    state->reset_ts_ns = now_ns + backoff_ns;

    return false;
}

uint64_t bench_compute_backoff_ns(const bench_state_t *state,
                                  const bench_policy_t *policy,
                                  uint32_t attempt) {
    if (!state || !policy) return 0;

    uint64_t base_ns = (uint64_t)policy->base_backoff_ms * 1000000ULL;
    uint64_t max_ns = (uint64_t)policy->max_backoff_ms * 1000000ULL;

    if (state->retry_after_sec > 0) {
        uint64_t retry_ns = (uint64_t)state->retry_after_sec * 1000000000ULL;
        if (retry_ns > max_ns) retry_ns = max_ns;
        return retry_ns;
    }

    double backoff = (double)base_ns;
    for (uint32_t i = 0; i < attempt; i++) {
        backoff *= policy->backoff_multiplier;
    }

    uint64_t result = (uint64_t)backoff;
    if (result > max_ns) result = max_ns;
    return result;
}
