#include <stdint.h>

enum exit_mode { ATR_TRAIL, FIXED_TARGET, TIME_STOP };

int32_t choose_exit(int32_t atr, int32_t fixed, int32_t bars,
                    enum exit_mode mode) {
    switch (mode) {
    case ATR_TRAIL: return atr;
    case FIXED_TARGET: return fixed;
    case TIME_STOP: return bars;
    default: return 0;
    }
}
