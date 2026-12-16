#include <stdint.h>
void paper_backtest_add_duration(uint64_t *hist, size_t bins, uint64_t dur) {
    if (!hist || !bins) return;
    size_t i = dur < bins ? dur : bins-1;
    hist[i]++;
}
