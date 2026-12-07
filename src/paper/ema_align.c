#include "cios.h"

int ema_mt_align(int tfs[3], uint64_t closes[3]) {
    if (!paper_only()) return 0;
    int a = ema_align(closes[0], tfs[0]);
    int b = ema_align(closes[1], tfs[1]);
    int c = ema_align(closes[2], tfs[2]);
    return a && b && c;
}
