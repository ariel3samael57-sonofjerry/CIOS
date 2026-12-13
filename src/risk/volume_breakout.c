#include <stdint.h>
bool session_volume_breakout(uint64_t vol, uint64_t thresh) {
    if (thresh == 0) return false;
    return vol > thresh;
}
