#include <stdint.h>
#include <stddef.h>

typedef struct {
    double max_drawdown;
    uint64_t max_drawdown_duration;
    uint64_t current_duration;
    double peak;
    int in_drawdown;
} DrawdownStats;

void drawdown_init(DrawdownStats *s) {
    s->max_drawdown = 0.0;
    s->max_drawdown_duration = 0;
    s->current_duration = 0;
    s->peak = 0.0;
    s->in_drawdown = 0;
}

void drawdown_update(DrawdownStats *s, double price, uint64_t timestamp) {
    (void)timestamp;
    if (price > s->peak) {
        s->peak = price;
        s->in_drawdown = 0;
        s->current_duration = 0;
    } else if (price < s->peak) {
        if (!s->in_drawdown) {
            s->in_drawdown = 1;
            s->current_duration = 1;
        } else {
            s->current_duration++;
        }
        double dd = (s->peak - price) / s->peak;
        if (dd > s->max_drawdown) {
            s->max_drawdown = dd;
            s->max_drawdown_duration = s->current_duration;
        } else if (dd == s->max_drawdown && s->current_duration > s->max_drawdown_duration) {
            s->max_drawdown_duration = s->current_duration;
        }
    } else {
        if (s->in_drawdown) {
            s->in_drawdown = 0;
            s->current_duration = 0;
        }
    }
}
