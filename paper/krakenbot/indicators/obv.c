#include "obv.h"

int64_t obv_update(int64_t prev, int64_t close, int64_t vol, int dir) {
    if (dir > 0) return prev + vol;
    if (dir < 0) return prev - vol;
    return prev;
}
