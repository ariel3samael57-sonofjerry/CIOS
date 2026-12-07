#include <stdint.h>

/* session-based volume profile indicator stub.
 * Renamed from session_vp_update (job #3389): that symbol is the
 * paper-only implementation in src/paper/session_vp.c
 * (int session_vp_update(struct paper_state*, uint64_t, uint64_t)).
 * This stub keeps its own name so the two never collide at link time. */
void indicators_session_vp_update(uint64_t vol, uint64_t price) {
    (void)vol;
    (void)price;
}
