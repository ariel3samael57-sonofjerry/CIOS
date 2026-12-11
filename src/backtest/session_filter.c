#include <stdint.h>
int cios_session_in(uint64_t ts, uint64_t open, uint64_t close) {
    if (close > open) return ts >= open && ts < close;
    return ts >= open || ts < close;
}
