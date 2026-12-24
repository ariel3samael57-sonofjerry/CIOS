#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double peak;
    double current;
    uint64_t drawdown_start;
    bool in_drawdown;
} DrawdownState;

typedef struct {
    double drawdown_duration;
    double max_drawdown;
} FitnessMetrics;

void drawdown_init(DrawdownState *s, double initial_value) {
    s->peak = initial_value;
    s->current = initial_value;
    s->drawdown_start = 0;
    s->in_drawdown = false;
}

void drawdown_update(DrawdownState *s, double new_value, uint64_t timestamp) {
    if (new_value > s->peak) {
        s->peak = new_value;
        s->in_drawdown = false;
    } else if (new_value < s->peak) {
        if (!s->in_drawdown) {
            s->in_drawdown = true;
            s->drawdown_start = timestamp;
        }
    }
    s->current = new_value;
}

FitnessMetrics drawdown_metrics(const DrawdownState *s, uint64_t current_time) {
    FitnessMetrics m = {0, 0};
    if (s->peak > 0) {
        m.max_drawdown = (s->peak - s->current) / s->peak;
        if (s->in_drawdown) {
            m.drawdown_duration = (double)(current_time - s->drawdown_start);
        }
    }
    return m;
}

double fitness_score(const FitnessMetrics *m) {
    return 1.0 - (m->max_drawdown * 0.5) - (m->drawdown_duration * 0.001);
}
