#include <stdint.h>
#include <stdbool.h>
#include <string.h>

typedef struct {
    char id[16];
    char deps[16][16];
    int dep_count;
    int priority;
    bool done;
    int stall_ticks;
} Job;

typedef struct {
    Job jobs[64];
    int count;
    int max_stall;
} Engine;

static int find_job(Engine *e, const char *id) {
    for (int i = 0; i < e->count; i++) {
        if (strcmp(e->jobs[i].id, id) == 0) return i;
    }
    return -1;
}

static bool is_blocked(Job *job, Engine *e) {
    for (int i = 0; i < job->dep_count; i++) {
        int di = find_job(e, job->deps[i]);
        if (di >= 0 && !e->jobs[di].done) return true;
    }
    return false;
}

static int compute_importance(Job *job, Engine *e) {
    int score = job->priority;
    if (is_blocked(job, e)) {
        score += 10;
    }
    if (job->stall_ticks > e->max_stall) {
        score += 5;
    }
    return score;
}

int engine_tick(Engine *e) {
    for (int i = 0; i < e->count; i++) {
        if (!e->jobs[i].done) {
            if (is_blocked(&e->jobs[i], e)) {
                e->jobs[i].stall_ticks++;
            } else {
                e->jobs[i].stall_ticks = 0;
            }
        }
    }
    return 0;
}

int engine_get_unblocker(Engine *e, char *out_id, size_t out_size) {
    int best_idx = -1;
    int best_score = -1;

    for (int i = 0; i < e->count; i++) {
        Job *job = &e->jobs[i];
        if (job->done) continue;

        bool is_unblocker = false;
        for (int j = 0; j < e->count; j++) {
            if (j == i) continue;
            if (e->jobs[j].done) continue;
            for (int k = 0; k < e->jobs[j].dep_count; k++) {
                if (strcmp(e->jobs[j].deps[k], job->id) == 0) {
                    is_unblocker = true;
                    break;
                }
            }
            if (is_unblocker) break;
        }

        if (!is_unblocker) continue;

        int score = compute_importance(job, e);
        if (score > best_score) {
            best_score = score;
            best_idx = i;
        }
    }

    if (best_idx < 0) return -1;

    strncpy(out_id, e->jobs[best_idx].id, out_size - 1);
    out_id[out_size - 1] = '\0';
    return 0;
}

int engine_detect_stall(Engine *e, const char *job_id) {
    int idx = find_job(e, job_id);
    if (idx < 0) return -1;
    if (e->jobs[idx].done) return 0;
    if (e->jobs[idx].stall_ticks > e->max_stall) return 1;
    return 0;
}

int engine_mark_done(Engine *e, const char *job_id) {
    int idx = find_job(e, job_id);
    if (idx < 0) return -1;
    e->jobs[idx].done = true;
    e->jobs[idx].stall_ticks = 0;
    return 0;
}

void engine_init(Engine *e, int max_stall) {
    memset(e, 0, sizeof(Engine));
    e->max_stall = max_stall;
}

int engine_add_job(Engine *e, const char *id, const char *deps[], int dep_count, int priority) {
    if (e->count >= 64) return -1;
    Job *job = &e->jobs[e->count];
    strncpy(job->id, id, 15);
    job->id[15] = '\0';
    job->dep_count = dep_count;
    for (int i = 0; i < dep_count && i < 16; i++) {
        strncpy(job->deps[i], deps[i], 15);
        job->deps[i][15] = '\0';
    }
    job->priority = priority;
    job->done = false;
    job->stall_ticks = 0;
    e->count++;
    return 0;
}

int engine_get_importance(Engine *e, const char *job_id) {
    int idx = find_job(e, job_id);
    if (idx < 0) return -1;
    return compute_importance(&e->jobs[idx], e);
}

int engine_is_false_done(Engine *e, const char *job_id) {
    int idx = find_job(e, job_id);
    if (idx < 0) return -1;
    if (!e->jobs[idx].done) return 0;
    for (int i = 0; i < e->jobs[idx].dep_count; i++) {
        int di = find_job(e, e->jobs[idx].deps[i]);
        if (di >= 0 && !e->jobs[di].done) return 1;
    }
    return 0;
}
