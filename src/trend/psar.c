#include <stdbool.h>

struct psar_state {
    double sar;
    double ep;
    double af;
    bool is_long;
};

static inline void psar_init(struct psar_state *s, double initial_sar, bool long_trend) {
    s->sar = initial_sar;
    s->ep = initial_sar;
    s->af = 0.02;
    s->is_long = long_trend;
}

static inline double psar_step(struct psar_state *s, double high, double low, double af_inc, double af_max) {
    double next_sar = s->sar + s->af * (s->ep - s->sar);
    if (s->is_long) {
        if (low < next_sar) { s->is_long = false; s->af = 0.02; s->ep = low; next_sar = s->ep; }
        else if (high > s->ep) { s->ep = high; if (s->af < af_max) s->af += af_inc; }
    } else {
        if (high > next_sar) { s->is_long = true; s->af = 0.02; s->ep = high; next_sar = s->ep; }
        else if (low < s->ep) { s->ep = low; if (s->af < af_max) s->af += af_inc; }
    }
    s->sar = next_sar;
    return next_sar;
}
