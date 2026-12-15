#include <stdint.h>

int run_batch_backtest(uint32_t variants) {
    if (variants > 200) variants = 200;
    for (uint32_t i = 0; i < variants; i++) {
        /* paper strategy eval */
        volatile uint32_t score = i * 17u;
        (void)score;
    }
    return 0;
}
