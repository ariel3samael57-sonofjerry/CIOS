#include <stdint.h>
#include <stdbool.h>
#include <stdatomic.h>
#include <string.h>

#define MAX_JOBS 1024
#define MAX_LEDGER_ENTRIES 4096
#define HYSTERESIS_HOURS 24

typedef enum {
    TIER_SMALL = 0,
    TIER_MEDIUM = 1,
    TIER_LARGE = 2,
    TIER_XLARGE = 3,
    TIER_COUNT = 4
} tier_t;

typedef enum {
    REASON_NONE = 0,
    REASON_TIER_UNAVAILABLE = 1,
    REASON_FLAP_DETECTED = 2,
    REASON_DECOMPOSE_FAILED = 3,
    REASON_RESOURCE_EXHAUSTED = 4,
    REASON_POLICY_CHANGE = 5
} block_reason_t;

typedef enum {
    STATE_PENDING = 0,
    STATE_BLOCKED = 1,
    STATE_RUNNING = 2,
    STATE_COMPLETE = 3,
    STATE_FAILED = 4
} job_state_t;

typedef struct {
    uint64_t job_id;
    uint64_t timestamp_ns;
    job_state_t from_state;
    job_state_t to_state;
    block_reason_t reason;
    uint64_t evidence_hash;
    tier_t required_tier;
    tier_t available_tier;
} ledger_entry_t;

typedef struct {
    uint64_t job_id;
    _Atomic(job_state_t) state;
    _Atomic(tier_t) required_tier;
    _Atomic(tier_t) available_tier;
    _Atomic(uint64_t) last_transition_ns;
    _Atomic(uint32_t) transition_count_24h;
    _Atomic(uint32_t) attempt_count;
    _Atomic(bool) decomposed;
    _Atomic(bool) writer_lock;
} job_blocked_info_t;

static job_blocked_info_t g_jobs[MAX_JOBS];
static ledger_entry_t g_ledger[MAX_LEDGER_ENTRIES];
static _Atomic(uint32_t) g_ledger_head = 0;
static _Atomic(uint32_t) g_job_count = 0;

static inline uint64_t now_ns(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000000000ULL + (uint64_t)ts.tv_nsec;
}

static inline uint64_t hash_evidence(const void *data, size_t len) {
    uint64_t h = 0x9e3779b97f4a7c15ULL;
    const uint8_t *p = (const uint8_t *)data;
    for (size_t i = 0; i < len; i++) {
        h ^= p[i];
        h *= 0x100000001b3ULL;
    }
    return h;
}

static bool try_acquire_writer(uint64_t job_id) {
    job_blocked_info_t *job = &g_jobs[job_id % MAX_JOBS];
    bool expected = false;
    return atomic_compare_exchange_strong(&job->writer_lock, &expected, true);
}

static void release_writer(uint64_t job_id) {
    job_blocked_info_t *job = &g_jobs[job_id % MAX_JOBS];
    atomic_store(&job->writer_lock, false);
}

static void record_transition(uint64_t job_id, job_state_t from, job_state_t to,
                              block_reason_t reason, uint64_t evidence_hash,
                              tier_t required, tier_t available) {
    uint32_t idx = atomic_fetch_add(&g_ledger_head, 1) % MAX_LEDGER_ENTRIES;
    ledger_entry_t *entry = &g_ledger[idx];
    entry->job_id = job_id;
    entry->timestamp_ns = now_ns();
    entry->from_state = from;
    entry->to_state = to;
    entry->reason = reason;
    entry->evidence_hash = evidence_hash;
    entry->required_tier = required;
    entry->available_tier = available;
}

static bool within_hysteresis(uint64_t job_id) {
    job_blocked_info_t *job = &g_jobs[job_id % MAX_JOBS];
    uint64_t last = atomic_load(&job->last_transition_ns);
    uint64_t now = now_ns();
    return (now - last) < (HYSTERESIS_HOURS * 3600ULL * 1000000000ULL);
}

static void increment_transition_count(uint64_t job_id) {
    job_blocked_info_t *job = &g_jobs[job_id % MAX_JOBS];
    uint64_t now = now_ns();
    uint64_t last = atomic_load(&job->last_transition_ns);
    uint32_t count = atomic_load(&job->transition_count_24h);

    if ((now - last) >= (24ULL * 3600ULL * 1000000000ULL)) {
        atomic_store(&job->transition_count_24h, 1);
    } else {
        atomic_fetch_add(&job->transition_count_24h, 1);
    }
    atomic_store(&job->last_transition_ns, now);
}

bool blocked_state_register_job(uint64_t job_id, tier_t required_tier) {
    if (job_id == 0) return false;

    job_blocked_info_t *job = &g_jobs[job_id % MAX_JOBS];
    if (atomic_load(&job->state) != STATE_PENDING) return false;

    atomic_store(&job->job_id, job_id);
    atomic_store(&job->state, STATE_PENDING);
    atomic_store(&job->required_tier, required_tier);
    atomic_store(&job->available_tier, TIER_SMALL);
    atomic_store(&job->last_transition_ns, 0);
    atomic_store(&job->transition_count_24h, 0);
    atomic_store(&job->attempt_count, 0);
    atomic_store(&job->decomposed, false);
    atomic_store(&job->writer_lock, false);

    atomic_fetch_add(&g_job_count, 1);
    return true;
}

bool blocked_state_attempt_decompose(uint64_t job_id, const void *spec, size_t spec_len) {
    if (!try_acquire_writer(job_id)) return false;

    job_blocked_info_t *job = &g_jobs[job_id % MAX_JOBS];
    uint32_t attempts = atomic_fetch_add(&job->attempt_count, 1) + 1;

    if (attempts == 1 && atomic_load(&job->state) == STATE_PENDING) {
        uint64_t evidence = hash_evidence(spec, spec_len);
        bool decomposed = (spec_len > 0);
        atomic_store(&job->decomposed, decomposed);

        if (decomposed) {
            record_transition(job_id, STATE_PENDING, STATE_PENDING,
                              REASON_NONE, evidence,
                              atomic_load(&job->required_tier),
                              atomic_load(&job->available_tier));
            release_writer(job_id);
            return true;
        }
    }

    release_writer(job_id);
    return false;
}

bool blocked_state_classify(uint64_t job_id, tier_t available_tier,
                            const void *evidence, size_t evidence_len) {
    if (!try_acquire_writer(job_id)) return false;

    job_blocked_info_t *job = &g_jobs[job_id % MAX_JOBS];
    job_state_t current = atomic_load(&job->state);
    tier_t required = atomic_load(&job->required_tier);
    bool decomposed = atomic_load(&job->decomposed);
    uint32_t transitions = atomic_load(&job->transition_count_24h);

    atomic_store(&job->available_tier, available_tier);

    if (current == STATE_BLOCKED) {
        if (available_tier >= required && !within_hysteresis(job_id)) {
            uint64_t ev_hash = hash_evidence(evidence, evidence_len);
            record_transition(job_id, STATE_BLOCKED, STATE_PENDING,
                              REASON_POLICY_CHANGE, ev_hash, required, available_tier);
            atomic_store(&job->state, STATE_PENDING);
            increment_transition_count(job_id);
            release_writer(job_id);
            return true;
        }
        release_writer(job_id);
        return false;
    }

    if (current != STATE_PENDING) {
        release_writer(job_id);
        return false;
    }

    if (available_tier >= required) {
        release_writer(job_id);
        return false;
    }

    if (transitions >= 1 && within_hysteresis(job_id)) {
        uint64_t ev_hash = hash_evidence(evidence, evidence_len);
        record_transition(job_id, STATE_PENDING, STATE_BLOCKED,
                          REASON_FLAP_DETECTED, ev_hash, required, available_tier);
        atomic_store(&job->state, STATE_BLOCKED);
        increment_transition_count(job_id);
        release_writer(job_id);
        return true;
    }

    if (atomic_load(&job->attempt_count) == 0 && !decomposed) {
        release_writer(job_id);
        return false;
    }

    uint64_t ev_hash = hash_evidence(evidence, evidence_len);
    block_reason_t reason = decomposed ? REASON_DECOMPOSE_FAILED : REASON_TIER_UNAVAILABLE;
    record_transition(job_id, STATE_PENDING, STATE_BLOCKED, reason, ev_hash, required, available_tier);
    atomic_store(&job->state, STATE_BLOCKED);
    increment_transition_count(job_id);

    release_writer(job_id);
    return true;
}

job_state_t blocked_state_get(uint64_t job_id) {
    job_blocked_info_t *job = &g_jobs[job_id % MAX_JOBS];
    return atomic_load(&job->state);
}

uint32_t blocked_state_get_blocked_count(void) {
    uint32_t count = 0;
    uint32_t total = atomic_load(&g_job_count);
    for (uint32_t i = 0; i < MAX_JOBS && i < total; i++) {
        if (atomic_load(&g_jobs[i].state) == STATE_BLOCKED) {
            count++;
        }
    }
    return count;
}

bool blocked_state_get_ledger_entry(uint32_t index, ledger_entry_t *out) {
    uint32_t head = atomic_load(&g_ledger_head);
    if (index >= head && index < MAX_LEDGER_ENTRIES) return false;
    if (index >= MAX_LEDGER_ENTRIES) return false;
    *out = g_ledger[index];
    return true;
}

bool blocked_state_verify_consistency(uint64_t timestamp_ns, uint32_t *out_count) {
    uint32_t count = 0;
    uint32_t total = atomic_load(&g_job_count);
    for (uint32_t i = 0; i < MAX_JOBS && i < total; i++) {
        job_blocked_info_t *job = &g_jobs[i];
        uint64_t last_trans = atomic_load(&job->last_transition_ns);
        if (last_trans <= timestamp_ns && atomic_load(&job->state) == STATE_BLOCKED) {
            count++;
        }
    }
    *out_count = count;
    return true;
}

bool blocked_state_has_decompose_record(uint64_t job_id) {
    job_blocked_info_t *job = &g_jobs[job_id % MAX_JOBS];
    return atomic_load(&job->decomposed);
}

uint32_t blocked_state_get_transitions_24h(uint64_t job_id) {
    job_blocked_info_t *job = &g_jobs[job_id % MAX_JOBS];
    return atomic_load(&job->transition_count_24h);
}
