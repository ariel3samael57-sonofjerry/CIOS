#include <stdint.h>

static int adx_trend_threshold(void) {
    return 25;
}

int paper_krakenbot_fitness(uint32_t adx) { return adx >= adx_trend_threshold(); }
