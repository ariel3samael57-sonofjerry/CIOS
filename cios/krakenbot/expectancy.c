#include <stdint.h>

/* expectancy = (win_rate * avg_win) - (loss_rate * avg_loss) */
int64_t expectancy_calc(const int64_t *pnl, size_t n) {
    if (!pnl || n == 0) return 0;
    int64_t wins = 0, losses = 0, sum_win = 0, sum_loss = 0;
    for (size_t i = 0; i < n; i++) {
        if (pnl[i] > 0) { wins++; sum_win += pnl[i]; }
        else if (pnl[i] < 0) { losses++; sum_loss -= pnl[i]; }
    }
    if (wins + losses == 0) return 0;
    int64_t wr = (wins * 10000) / (wins + losses);
    int64_t aw = wins ? (sum_win * 10000) / wins : 0;
    int64_t al = losses ? (sum_loss * 10000) / losses : 0;
    return ((wr * aw) / 10000) - (((10000 - wr) * al) / 10000);
}
