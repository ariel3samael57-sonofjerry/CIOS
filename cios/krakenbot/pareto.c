#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double rsi_period;
    double bb_std;
    double fitness;
    bool dominated;
} ParetoPoint;

static bool dominates(const ParetoPoint *a, const ParetoPoint *b) {
    if (a->rsi_period <= b->rsi_period && a->bb_std <= b->bb_std) {
        return a->rsi_period < b->rsi_period || a->bb_std < b->bb_std;
    }
    return false;
}

int pareto_optimize(ParetoPoint *points, size_t n) {
    if (!points || n == 0) return 0;

    for (size_t i = 0; i < n; i++) {
        points[i].dominated = false;
        for (size_t j = 0; j < n; j++) {
            if (i != j && dominates(&points[j], &points[i])) {
                points[i].dominated = true;
                break;
            }
        }
    }

    size_t count = 0;
    for (size_t i = 0; i < n; i++) {
        if (!points[i].dominated) {
            points[count++] = points[i];
        }
    }
    return (int)count;
}

int main(void) {
    ParetoPoint pts[3] = {
        {14.0, 2.0, 0.9, false},
        {10.0, 1.5, 0.8, false},
        {14.0, 2.5, 0.7, false}
    };
    int n = pareto_optimize(pts, 3);
    return n == 2 ? 0 : 1;
}
