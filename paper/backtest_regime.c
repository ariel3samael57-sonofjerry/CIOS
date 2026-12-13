#include "state.h"

void regime_switch_log(state_t *s, int new_regime) {
    if (s->regime != new_regime) {
        s->regime = new_regime;
        log_event("regime_switch", new_regime);
    }
}
