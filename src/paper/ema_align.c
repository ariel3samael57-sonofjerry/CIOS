#include <stdbool.h>

bool multi_tf_ema_aligned(double ema1_short, double ema1_long,
                        double ema2_short, double ema2_long,
                        double ema3_short, double ema3_long) {
    bool tf1 = ema1_short > ema1_long;
    bool tf2 = ema2_short > ema2_long;
    bool tf3 = ema3_short > ema3_long;
    return tf1 && tf2 && tf3;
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
