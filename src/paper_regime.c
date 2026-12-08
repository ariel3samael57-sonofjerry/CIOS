#include <stdint.h>

static uint32_t hmm_state = 0;

uint32_t paper_regime_switch(uint32_t obs) {
    hmm_state = (hmm_state + obs) & 1;
    return hmm_state;
}
