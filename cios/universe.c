#include <stdint.h>
#include <stdbool.h>

typedef struct {
    char symbol[8];
    double liquidity;
    double volatility;
} Pair;

typedef struct {
    Pair pairs[64];
    size_t count;
    size_t selected[16];
    size_t selected_count;
} Universe;

static bool is_valid_pair(const Pair *p) {
    return p->liquidity > 1000000.0 && p->volatility < 0.05;
}

static int compare_pairs(const void *a, const void *b) {
    const Pair *pa = (const Pair *)a;
    const Pair *pb = (const Pair *)b;
    double score_a = pa->liquidity / (pa->volatility + 1e-9);
    double score_b = pb->liquidity / (pb->volatility + 1e-9);
    if (score_a > score_b) return -1;
    if (score_a < score_b) return 1;
    return 0;
}

void universe_select(Universe *u, size_t max_select) {
    u->selected_count = 0;
    if (u->count == 0 || max_select == 0) return;
    
    size_t valid_count = 0;
    for (size_t i = 0; i < u->count; i++) {
        if (is_valid_pair(&u->pairs[i])) {
            u->pairs[valid_count++] = u->pairs[i];
        }
    }
    
    for (size_t i = 0; i < valid_count && u->selected_count < max_select; i++) {
        u->selected[u->selected_count++] = i;
    }
}

void universe_init(Universe *u) {
    u->count = 0;
    u->selected_count = 0;
}
