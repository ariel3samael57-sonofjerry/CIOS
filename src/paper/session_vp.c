#include "cios.h"

/* paper-only session volume profile indicator */
int session_vp_update(struct paper_state *ps, uint64_t vol, uint64_t ts) {
    if (!ps || ps->live) return -1;
    if (ts < ps->session_start) ps->session_start = ts;
    ps->vol_profile[ps->bucket] += vol;
    return 0;
}

uint64_t session_vp_get(const struct paper_state *ps, int bucket) {
    if (!ps || ps->live) return 0;
    return ps->vol_profile[bucket];
}
