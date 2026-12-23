#include <stdint.h>
#include <stddef.h>

typedef struct {
    double bid_depth;
    double ask_depth;
} ofi_state_t;

double ofi_compute(const ofi_state_t *s) {
    double total = s->bid_depth + s->ask_depth;
    if (total <= 0.0) return 0.0;
    return (s->bid_depth - s->ask_depth) / total;
}

void ofi_update(
    ofi_state_t *s,
    double bid_delta,
    double ask_delta
) {
    s->bid_depth += bid_delta;
    s->ask_depth += ask_delta;
    if (s->bid_depth < 0.0) s->bid_depth = 0.0;
    if (s->ask_depth < 0.0) s->ask_depth = 0.0;
}

int ofi_risk_breach(const ofi_state_t *s, double threshold) {
    double val = ofi_compute(s);
    if (val < 0.0) val = -val;
    return val >= threshold;
}

void ofi_reset(ofi_state_t *s) {
    s->bid_depth = 0.0;
    s->ask_depth = 0.0;
}

double ofi_simulate_step(
    ofi_state_t *s,
    double bid_flow,
    double ask_flow
) {
    ofi_update(s, bid_flow, ask_flow);
    return ofi_compute(s);
}
