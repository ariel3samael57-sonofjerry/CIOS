#include <stdint.h>
#include <stddef.h>

typedef struct {
    double peak;
    double trough;
    int64_t peak_time;
    int64_t trough_time;
    int64_t max_duration;
    int64_t current_duration;
} DrawdownTracker;

void drawdown_init(DrawdownTracker *t, double initial_value, int64_t start_time) {
    t->peak = initial_value;
    t->trough = initial_value;
    t->peak_time = start_time;
    t->trough_time = start_time;
    t->max_duration = 0;
    t->current_duration = 0;
}

void drawdown_update(DrawdownTracker *t, double value, int64_t time) {
    if (value > t->peak) {
        t->peak = value;
        t->peak_time = time;
        t->trough = value;
        t->trough_time = time;
        t->current_duration = 0;
    } else {
        if (value < t->trough) {
            t->trough = value;
            t->trough_time = time;
        }
        t->current_duration = time - t->peak_time;
        if (t->current_duration > t->max_duration) {
            t->max_duration = t->current_duration;
        }
    }
}

int64_t drawdown_get_max_duration(const DrawdownTracker *t) {
    return t->max_duration;
}

double drawdown_get_max_drawdown_pct(const DrawdownTracker *t) {
    if (t->peak == 0.0) return 0.0;
    return (t->peak - t->trough) / t->peak;
}
