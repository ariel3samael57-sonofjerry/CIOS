#include <stdint.h>
static inline uint64_t vol_target(uint64_t pos, uint64_t vol, uint64_t tgt) {
    if (vol == 0) return pos;
    return (pos * tgt) / vol;
}
