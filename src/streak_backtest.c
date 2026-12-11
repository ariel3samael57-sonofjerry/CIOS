#include <stdint.h>

int filter_win_streak(uint32_t wins, uint32_t threshold) {
    if (wins >= threshold) {
        return 1;
    }
    return 0;
}

int run_paper_backtest(uint32_t *streaks, size_t n, uint32_t thresh) {
    int pass = 0;
    for (size_t i = 0; i < n; i++) pass += filter_win_streak(streaks[i], thresh);
    return pass;
}
