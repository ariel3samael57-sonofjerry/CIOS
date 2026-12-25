#include <stdint.h>
#include <stddef.h>

typedef struct {
    float score;
    float diversity;
} Strategy;

typedef struct {
    const Strategy *strategies;
    size_t count;
    size_t top_n;
    float diversity_penalty;
} EnsembleConfig;

typedef struct {
    float weights[16];
    size_t selected_count;
} EnsembleResult;

static int cmp_score(const void *a, const void *b) {
    const Strategy *sa = *(const Strategy *const *)a;
    const Strategy *sb = *(const Strategy *const *)b;
    if (sa->score < sb->score) return 1;
    if (sa->score > sb->score) return -1;
    return 0;
}

void ensemble_vote(const EnsembleConfig *cfg, EnsembleResult *out) {
    if (!cfg || !out || !cfg->strategies || cfg->count == 0) {
        out->selected_count = 0;
        return;
    }

    size_t n = cfg->top_n < cfg->count ? cfg->top_n : cfg->count;
    if (n > 16) n = 16;

    const Strategy *top[16];
    for (size_t i = 0; i < n; i++) top[i] = &cfg->strategies[i];

    float total = 0.0f;
    for (size_t i = 0; i < n; i++) {
        float w = top[i]->score - (cfg->diversity_penalty * top[i]->diversity);
        if (w < 0.0f) w = 0.0f;
        out->weights[i] = w;
        total += w;
    }

    if (total > 0.0f) {
        for (size_t i = 0; i < n; i++) out->weights[i] /= total;
    } else {
        for (size_t i = 0; i < n; i++) out->weights[i] = 1.0f / (float)n;
    }
    out->selected_count = n;
}
