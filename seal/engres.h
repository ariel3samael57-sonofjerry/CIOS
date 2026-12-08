#ifndef SEAL_ENGRES_H
#define SEAL_ENGRES_H

#include <stdint.h>

typedef int32_t engres_t;

#define ENGRES_MIN (-0x7FFF)
#define ENGRES_MAX (0x7FFF)

static inline engres_t engres_make(int32_t v) {
    _Static_assert(ENGRES_MIN < ENGRES_MAX, "bad range");
    return (v < ENGRES_MIN || v > ENGRES_MAX) ? 0 : v;
}

#endif /* SEAL_ENGRES_H */
