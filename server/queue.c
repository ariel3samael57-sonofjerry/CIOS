#include <stdint.h>
#include <stdbool.h>
#include <string.h>

#define MAX_PROVIDERS 32
#define MAX_JOBS_PER_CYCLE 64
#define TIER_COUNT 4

typedef enum {
    TIER_TINY = 0,
    TIER_LOCAL = 1,
    TIER_FREE = 2,
    TIER_PRIORITY = 3
} job_tier_t;

typedef struct {
    char name[32];
    uint32_t quota_per_cycle;
    uint32_t used_this_cycle;
    uint32_t headroom;
    bool alive;
    job_tier_t preferred_tier;
} provider_t;

typedef struct {
    uint64_t id;
    job_tier_t tier;
    uint32_t provider_idx;
    bool claimed;
} job_t;

static provider_t providers[MAX_PROVIDERS];
static uint32_t provider_count = 0;
static job_t pending_jobs[MAX_JOBS_PER_CYCLE];
static uint32_t pending_count = 0;
static uint32_t cycle_claims = 0;
static uint32_t cycle_bounces = 0;
static uint32_t total_claims_24h = 0;
static uint32_t total_bounces_24h = 0;

void queue_init(void) {
    memset(providers, 0, sizeof(providers));
    provider_count = 0;
    pending_count = 0;
    cycle_claims = 0;
    cycle_bounces = 0;
}

int queue_register_provider(const char *name, uint32_t quota, job_tier_t tier) {
    if (provider_count >= MAX_PROVIDERS) return -1;
    provider_t *p = &providers[provider_count];
    strncpy(p->name, name, sizeof(p->name) - 1);
    p->quota_per_cycle = quota;
    p->used_this_cycle = 0;
    p->headroom = quota;
    p->alive = true;
    p->preferred_tier = tier;
    return provider_count++;
}

void queue_provider_heartbeat(uint32_t idx, bool alive, uint32_t headroom) {
    if (idx >= provider_count) return;
    providers[idx].alive = alive;
    providers[idx].headroom = headroom;
}

int queue_submit_job(uint64_t id, job_tier_t tier) {
    if (pending_count >= MAX_JOBS_PER_CYCLE) return -1;
    pending_jobs[pending_count++] = (job_t){.id = id, .tier = tier, .provider_idx = UINT32_MAX, .claimed = false};
    return 0;
}

static int find_provider_for_tier(job_tier_t tier) {
    for (job_tier_t t = TIER_TINY; t <= tier; t++) {
        for (uint32_t i = 0; i < provider_count; i++) {
            provider_t *p = &providers[i];
            if (!p->alive) continue;
            if (p->preferred_tier != t) continue;
            if (p->used_this_cycle >= p->quota_per_cycle) continue;
            if (p->headroom == 0) continue;
            return (int)i;
        }
    }
    return -1;
}

uint32_t queue_claim_cycle(job_t *out_jobs, uint32_t max_out) {
    cycle_claims = 0;
    cycle_bounces = 0;
    uint32_t claimed = 0;

    for (uint32_t i = 0; i < pending_count && claimed < max_out; i++) {
        job_t *job = &pending_jobs[i];
        if (job->claimed) continue;

        int provider_idx = find_provider_for_tier(job->tier);
        if (provider_idx < 0) {
            continue;
        }

        provider_t *p = &providers[provider_idx];
        if (p->used_this_cycle >= p->quota_per_cycle || p->headroom == 0) {
            job->claimed = false;
            cycle_bounces++;
            continue;
        }

        job->provider_idx = provider_idx;
        job->claimed = true;
        p->used_this_cycle++;
        p->headroom--;
        out_jobs[claimed++] = *job;
    }

    if (claimed == 0) {
        return 0;
    }

    total_claims_24h += claimed;
    total_bounces_24h += cycle_bounces;

    uint32_t remaining = pending_count;
    uint32_t write_idx = 0;
    for (uint32_t i = 0; i < pending_count; i++) {
        if (!pending_jobs[i].claimed) {
            pending_jobs[write_idx++] = pending_jobs[i];
        } else {
            remaining--;
        }
    }
    pending_count = remaining;

    return claimed;
}

void queue_return_job(uint64_t job_id, bool executed) {
    for (uint32_t i = 0; i < pending_count; i++) {
        if (pending_jobs[i].id == job_id && pending_jobs[i].claimed) {
            provider_t *p = &providers[pending_jobs[i].provider_idx];
            if (p->used_this_cycle > 0) p->used_this_cycle--;
            p->headroom++;
            if (!executed) {
                pending_jobs[i].claimed = false;
                pending_jobs[i].provider_idx = UINT32_MAX;
                cycle_bounces++;
                total_bounces_24h++;
            } else {
                for (uint32_t j = i; j + 1 < pending_count; j++) {
                    pending_jobs[j] = pending_jobs[j + 1];
                }
                pending_count--;
            }
            break;
        }
    }
}

void queue_cycle_reset(void) {
    for (uint32_t i = 0; i < provider_count; i++) {
        providers[i].used_this_cycle = 0;
        providers[i].headroom = providers[i].quota_per_cycle;
    }
    cycle_claims = 0;
    cycle_bounces = 0;
}

float queue_bounce_rate_24h(void) {
    if (total_claims_24h == 0) return 0.0f;
    return (float)total_bounces_24h / (float)total_claims_24h;
}

bool queue_priority_starved(void) {
    for (uint32_t i = 0; i < pending_count; i++) {
        if (pending_jobs[i].tier == TIER_PRIORITY && !pending_jobs[i].claimed) {
            int provider_idx = find_provider_for_tier(TIER_PRIORITY);
            if (provider_idx >= 0) return true;
        }
    }
    return false;
}
