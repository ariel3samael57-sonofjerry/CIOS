#include <stdint.h>

typedef struct {
    double peak;
    double current;
    int64_t peak_time;
    int64_t current_time;
    int in_drawdown;
} dd_state_t;

typedef struct {
    double max_drawdown;
    double avg_drawdown;
    int64_t max_dd_duration;
    int64_t avg_dd_duration;
    int64_t max_recovery_time;
    int64_t avg_recovery_time;
    int dd_count;
    int recovery_count;
} dd_metrics_t;

void dd_update(dd_state_t *s, dd_metrics_t *m, double price, int64_t time) {
    if (price > s->peak) {
        if (s->in_drawdown) {
            int64_t duration = time - s->peak_time;
            if (duration > m->max_dd_duration) m->max_dd_duration = duration;
            m->avg_dd_duration += duration;
            m->dd_count++;
            s->in_drawdown = 0;
        }
        s->peak = price;
        s->peak_time = time;
    } else if (price < s->peak) {
        if (!s->in_drawdown) {
            s->in_drawdown = 1;
        }
        double dd = (s->peak - price) / s->peak;
        if (dd > m->max_drawdown) m->max_drawdown = dd;
        m->avg_drawdown += dd;
    }
    s->current = price;
    s->current_time = time;
}

void dd_finalize(dd_state_t *s, dd_metrics_t *m) {
    if (s->in_drawdown) {
        int64_t duration = s->current_time - s->peak_time;
        if (duration > m->max_dd_duration) m->max_dd_duration = duration;
        m->avg_dd_duration += duration;
        m->dd_count++;
    }
    if (m->dd_count > 0) m->avg_dd_duration /= m->dd_count;
    if (m->dd_count > 0) m->avg_drawdown /= m->dd_count;
}
