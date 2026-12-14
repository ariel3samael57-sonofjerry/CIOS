#include <stdint.h>

static inline int64_t expectancy(int64_t win_rate, int64_t avg_win, int64_t loss_rate, int64_t avg_loss) {
    return (win_rate * avg_win) - (loss_rate * avg_loss);
}

int64_t evolve_report_expectancy(int64_t wr, int64_t aw, int64_t lr, int64_t al) {
    return expectancy(wr, aw, lr, al);
}
