#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint32_t id;
    uint32_t score;
    bool queued;
    bool unblocked;
    bool verified;
} Task;

typedef struct {
    Task tasks[16];
    uint32_t count;
} Queue;

static bool is_safe(uint32_t score) {
    return score < 100;
}

static bool is_human_required(uint32_t score) {
    return score >= 100;
}

void auto_improve(Queue *q) {
    for (uint32_t i = 0; i < q->count; i++) {
        Task *t = &q->tasks[i];
        if (is_human_required(t->score)) {
            continue;
        }
        if (!t->queued) {
            t->queued = true;
        }
        if (!t->unblocked) {
            t->unblocked = true;
        }
        if (is_safe(t->score)) {
            t->verified = true;
        }
    }
}

bool auto_improve_ready(Queue *q) {
    for (uint32_t i = 0; i < q->count; i++) {
        if (!q->tasks[i].verified) return false;
    }
    return true;
}
