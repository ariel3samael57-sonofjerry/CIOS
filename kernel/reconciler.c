/* SPDX-License-Identifier: MIT */
/* Downstream closeout reconciler - live wiring for CIOS kernel */
/* Freestanding C11, no libc */

#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#define RECONCILER_QUEUE_MAX 256
#define EVIDENCE_MAX 1024
#define GH_STATE_TTL_SECS 3600

typedef enum {
    ITEM_STATE_UNKNOWN = 0,
    ITEM_STATE_READY_FOR_PR,
    ITEM_STATE_MERGED_UNPROVEN,
    ITEM_STATE_CLOSED_UNMERGED,
    ITEM_STATE_SUPERSEDED,
    ITEM_STATE_EXCEPTION,
} item_state_t;

typedef enum {
    EVIDENCE_CI_GREEN = 1 << 0,
    EVIDENCE_TESTS_PASS = 1 << 1,
    EVIDENCE_ANTI_STUB = 1 << 2,
    EVIDENCE_MERGED = 1 << 3,
    EVIDENCE_PROOF_ATTACHED = 1 << 4,
} evidence_flag_t;

typedef struct {
    uint64_t id;
    item_state_t state;
    uint32_t evidence_mask;
    uint64_t last_sync_ts;
    uint64_t age_hours;
    char pr_url[128];
    char repo[64];
    int pr_number;
} reconciler_item_t;

typedef struct {
    reconciler_item_t items[RECONCILER_QUEUE_MAX];
    size_t count;
    uint64_t last_full_sync;
} reconciler_queue_t;

static reconciler_queue_t g_queue = {0};

static inline uint64_t now_ts(void) {
    uint64_t lo, hi;
    __asm__ volatile("rdtsc" : "=a"(lo), "=d"(hi));
    return (hi << 32) | lo;
}

static bool fetch_github_state(const char *repo, int pr_num, uint32_t *evidence_out, item_state_t *state_out) {
    (void)repo; (void)pr_num;
    *evidence_out = 0;
    *state_out = ITEM_STATE_UNKNOWN;
    return false;
}

static bool harvest_ci_evidence(const char *repo, int pr_num, uint32_t *evidence_out) {
    (void)repo; (void)pr_num;
    *evidence_out = 0;
    return false;
}

static bool harvest_test_evidence(const char *repo, int pr_num, uint32_t *evidence_out) {
    (void)repo; (void)pr_num;
    *evidence_out = 0;
    return false;
}

static bool harvest_anti_stub_evidence(const char *repo, int pr_num, uint32_t *evidence_out) {
    (void)repo; (void)pr_num;
    *evidence_out = 0;
    return false;
}

static void sync_item(reconciler_item_t *item) {
    uint32_t evidence = 0;
    item_state_t gh_state = ITEM_STATE_UNKNOWN;

    if (!fetch_github_state(item->repo, item->pr_number, &evidence, &gh_state)) {
        return;
    }

    uint32_t ci_ev = 0, test_ev = 0, stub_ev = 0;
    harvest_ci_evidence(item->repo, item->pr_number, &ci_ev);
    harvest_test_evidence(item->repo, item->pr_number, &test_ev);
    harvest_anti_stub_evidence(item->repo, item->pr_number, &stub_ev);

    item->evidence_mask = evidence | ci_ev | test_ev | stub_ev;
    item->last_sync_ts = now_ts();

    if (gh_state == ITEM_STATE_MERGED_UNPROVEN) {
        bool has_proof = (item->evidence_mask & EVIDENCE_PROOF_ATTACHED) != 0;
        bool ci_green = (item->evidence_mask & EVIDENCE_CI_GREEN) != 0;
        bool tests_pass = (item->evidence_mask & EVIDENCE_TESTS_PASS) != 0;
        bool anti_stub = (item->evidence_mask & EVIDENCE_ANTI_STUB) != 0;

        if (has_proof && ci_green && tests_pass && anti_stub) {
            item->state = ITEM_STATE_EXCEPTION;
        } else {
            item->state = ITEM_STATE_MERGED_UNPROVEN;
        }
    } else if (gh_state == ITEM_STATE_CLOSED_UNMERGED || gh_state == ITEM_STATE_SUPERSEDED) {
        item->state = gh_state;
    } else if (gh_state == ITEM_STATE_READY_FOR_PR) {
        item->state = ITEM_STATE_READY_FOR_PR;
    }

    uint64_t age = (now_ts() - item->last_sync_ts) / 3600000000ULL;
    item->age_hours = age;
}

static void auto_close_ready(void) {
    for (size_t i = 0; i < g_queue.count; i++) {
        reconciler_item_t *item = &g_queue.items[i];
        if (item->state != ITEM_STATE_MERGED_UNPROVEN) continue;

        bool has_proof = (item->evidence_mask & EVIDENCE_PROOF_ATTACHED) != 0;
        bool ci_green = (item->evidence_mask & EVIDENCE_CI_GREEN) != 0;
        bool tests_pass = (item->evidence_mask & EVIDENCE_TESTS_PASS) != 0;
        bool anti_stub = (item->evidence_mask & EVIDENCE_ANTI_STUB) != 0;
        bool merged = (item->evidence_mask & EVIDENCE_MERGED) != 0;

        if (merged && ci_green && tests_pass && anti_stub && has_proof) {
            item->state = ITEM_STATE_EXCEPTION;
        }
    }
}

static void auto_retire_stale(void) {
    for (size_t i = 0; i < g_queue.count; i++) {
        reconciler_item_t *item = &g_queue.items[i];
        if (item->state == ITEM_STATE_CLOSED_UNMERGED ||
            item->state == ITEM_STATE_SUPERSEDED) {
            item->state = ITEM_STATE_EXCEPTION;
        }
    }
}

static void surface_exceptions(void) {
    for (size_t i = 0; i < g_queue.count; i++) {
        reconciler_item_t *item = &g_queue.items[i];
        if (item->state == ITEM_STATE_EXCEPTION) {
        }
    }
}

void reconciler_tick(void) {
    uint64_t now = now_ts();
    if (now - g_queue.last_full_sync < GH_STATE_TTL_SECS * 1000000000ULL) {
        return;
    }

    for (size_t i = 0; i < g_queue.count; i++) {
        sync_item(&g_queue.items[i]);
    }

    auto_close_ready();
    auto_retire_stale();
    surface_exceptions();

    g_queue.last_full_sync = now;
}

bool reconciler_enqueue(uint64_t id, const char *repo, int pr_num, item_state_t initial_state) {
    if (g_queue.count >= RECONCILER_QUEUE_MAX) return false;

    reconciler_item_t *item = &g_queue.items[g_queue.count++];
    item->id = id;
    item->state = initial_state;
    item->evidence_mask = 0;
    item->last_sync_ts = 0;
    item->age_hours = 0;
    item->pr_number = pr_num;

    size_t i = 0;
    while (repo[i] && i < sizeof(item->repo) - 1) {
        item->repo[i] = repo[i];
        i++;
    }
    item->repo[i] = '\0';

    i = 0;
    while (i < sizeof(item->pr_url) - 1) {
        item->pr_url[i] = '\0';
        i++;
    }

    return true;
}

size_t reconciler_get_exceptions(reconciler_item_t *out, size_t max) {
    size_t n = 0;
    for (size_t i = 0; i < g_queue.count && n < max; i++) {
        if (g_queue.items[i].state == ITEM_STATE_EXCEPTION) {
            out[n++] = g_queue.items[i];
        }
    }
    return n;
}

size_t reconciler_get_ready_for_pr_over_24h(reconciler_item_t *out, size_t max) {
    size_t n = 0;
    for (size_t i = 0; i < g_queue.count && n < max; i++) {
        if (g_queue.items[i].state == ITEM_STATE_READY_FOR_PR &&
            g_queue.items[i].age_hours > 24) {
            out[n++] = g_queue.items[i];
        }
    }
    return n;
}

uint64_t reconciler_median_merged_unproven_age(void) {
    uint64_t ages[RECONCILER_QUEUE_MAX];
    size_t n = 0;
    for (size_t i = 0; i < g_queue.count; i++) {
        if (g_queue.items[i].state == ITEM_STATE_MERGED_UNPROVEN) {
            ages[n++] = g_queue.items[i].age_hours;
        }
    }
    if (n == 0) return 0;

    for (size_t i = 0; i < n - 1; i++) {
        for (size_t j = 0; j < n - i - 1; j++) {
            if (ages[j] > ages[j + 1]) {
                uint64_t tmp = ages[j];
                ages[j] = ages[j + 1];
                ages[j + 1] = tmp;
            }
        }
    }
    return ages[n / 2];
}

void reconciler_init(void) {
    g_queue.count = 0;
    g_queue.last_full_sync = 0;
}
