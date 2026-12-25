#include <stdint.h>
#include <stddef.h>

typedef struct {
    double spot;
    double barrier;
    double strike;
    int is_up;
    int is_in;
} BarrierState;

double payoff_barrier(const BarrierState *s, double terminal) {
    if (s->is_up) {
        if (s->spot >= s->barrier) return 0.0;
        if (terminal > s->strike) return terminal - s->strike;
        return 0.0;
    } else {
        if (s->spot <= s->barrier) return 0.0;
        if (terminal < s->strike) return s->strike - terminal;
        return 0.0;
    }
}

void update_barrier_state(BarrierState *s, double new_spot) {
    if (s->is_up) {
        if (new_spot >= s->barrier) {
            s->is_in = 0;
        }
    } else {
        if (new_spot <= s->barrier) {
            s->is_in = 0;
        }
    }
    s->spot = new_spot;
}

double payoff_asian(const double *path, size_t n, double strike) {
    if (n == 0) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += path[i];
    }
    double avg = sum / (double)n;
    if (avg > strike) return avg - strike;
    return 0.0;
}
