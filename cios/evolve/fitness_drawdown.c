#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double peak;
    double current;
    uint64_t drawdown_start;
    uint64_t max_duration;
    bool in_drawdown;
} DrawdownTracker;

void drawdown_init(DrawdownTracker *t, double initial_value) {
    t->peak = initial_value;
    t->current = initial_value;
    t->drawdown_start = 0;
    t->max_duration = 0;
    t->in_drawdown = false;
}

void drawdown_update(DrawdownTracker *t, double value, uint64_t timestamp) {
    if (value > t->peak) {
        t->peak = value;
        t->in_drawdown = false;
    }
    
    if (value < t->peak) {
        if (!t->in_drawdown) {
            t->in_drawdown = true;
            t->drawdown_start = timestamp;
        }
    } else {
        t->in_drawdown = false;
    }
    
    if (t->in_drawdown) {
        uint64_t duration = timestamp - t->drawdown_start;
        if (duration > t->max_duration) {
            t->max_duration = duration;
        }
    }
    
    t->current = value;
}

double fitness_weight_by_drawdown(const DrawdownTracker *t, double base_fitness) {
    if (t->max_duration == 0) return base_fitness;
    return base_fitness / (1.0 + (double)t->max_duration);
}
