#include <stdint.h>

/* multi-timeframe EMA alignment for paper fitness */
int ema_alignment(uint64_t tf1_ema, uint64_t tf2_ema, uint64_t tf3_ema) {
    if (tf1_ema > tf2_ema && tf2_ema > tf3_ema) return 1;
    if (tf1_ema < tf2_ema && tf2_ema < tf3_ema) return -1;
    return 0;
}

int paper_fitness_update(uint64_t *score, uint64_t tf1, uint64_t tf2, uint64_t tf3) {
    int align = ema_alignment(tf1, tf2, tf3);
    *score += (uint64_t)(align > 0 ? 2 : (align < 0 ? 1 : 0));
    return align;
}
