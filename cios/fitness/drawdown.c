#include <stdint.h>
#include <stddef.h>

typedef struct {
    double peak;
    double current;
    int64_t peak_time;
    int64_t current_time;
    int64_t max_duration;
    int64_t current_duration;
    int in_drawdown;
} DrawdownTracker;

void drawdown_init(DrawdownTracker *t, double initial_value, int64_t initial_time) {
    t->peak = initial_value;
    t->current = initial_value;
    t->peak_time = initial_time;
    t->current_time = initial_time;
    t->max_duration = 0;
    t->current_duration = 0;
    t->in_drawdown = 0;
}

void drawdown_update(DrawdownTracker *t, double value, int64_t time) {
    if (value > t->peak) {
        t->peak = value;
        t->peak_time = time;
        t->in_drawdown = 0;
        t->current_duration = 0;
    } else if (value < t->peak) {
        if (!t->in_drawdown) {
            t->in_drawdown = 1;
            t->current_duration = 0;
        }
        t->current_duration = time - t->peak_time;
        if (t->current_duration > t->max_duration) {
            t->max_duration = t->current_duration;
        }
    }
    t->current = value;
    t->current_time = time;
}

int64_t drawdown_get_max_duration(const DrawdownTracker *t) {
    return t->max_duration;
}
