#include <stdint.h>

int64_t paper_fitness_obv_div(int64_t obv, int64_t price, int64_t vol) {
    static int64_t prev_obv = 0;
    static int64_t prev_price = 0;
    int64_t div = 0;
    if ((price > prev_price && obv < prev_obv) || (price < prev_price && obv > prev_obv)) div = 1;
    prev_obv = obv; prev_price = price; (void)vol;
    return div;
}
