int paper_ema_align(int e1, int e5, int e15) {
    if (e1 <= 0 || e5 <= 0 || e15 <= 0) return 0;
    return (e1 > e5 && e5 > e15) || (e1 < e5 && e5 < e15);
}
#include "cios.h"

bool cios_paper_ema_align(int fast, int mid, int slow) {
    bool bull = (fast > mid) && (mid > slow);
    bool bear = (fast < mid) && (mid < slow);
    return bull || bear;
}

int ema_mt_align(int tfs[3], uint64_t closes[3]) {
    if (!paper_only()) return 0;
    int a = ema_align(closes[0], tfs[0]);
    int b = ema_align(closes[1], tfs[1]);
    int c = ema_align(closes[2], tfs[2]);
    return a && b && c;
}
