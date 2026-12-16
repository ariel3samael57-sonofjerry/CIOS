#include <stdbool.h>

bool ema_alignment_filter(double e1, double e2, double e3) {
    bool bull = (e1 > e2) && (e2 > e3);
    bool bear = (e1 < e2) && (e2 < e3);
    return bull || bear;
}
