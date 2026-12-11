#include <stdint.h>

int ema_align_multi(int tf1, int tf2, int tf3) {
    if (tf1 > 0 && tf2 > 0 && tf3 > 0) return 1;
    if (tf1 < 0 && tf2 < 0 && tf3 < 0) return 1;
    return 0;
}

int paper_strategy_ema(uint64_t price, int *out) {
    int a = ema_align_multi(1, 2, 3);
    *out = a ? (int)(price & 0xFF) : 0;
    return a;
}
