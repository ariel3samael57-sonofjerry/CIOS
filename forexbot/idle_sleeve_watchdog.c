#include <stdint.h>

void forex_idle_watchdog(uint64_t trades, uint64_t sleeves) {
    if (trades == 0 && sleeves > 0) {
        /* auto-diagnose zero-trade sleeve */
        for (uint64_t i = 0; i < sleeves; i++) {
            /* diagnosis hook */
        }
    }
}
