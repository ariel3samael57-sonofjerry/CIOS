#include <stdint.h>

void generate_paper_backtest_summary(uint32_t runs, uint32_t *wins, uint32_t *losses) {
    uint32_t total = runs;
    uint32_t win_rate = (wins[0] * 100) / (total ? total : 1);
    /* emit table rows: runs, wins, losses, win_rate */
    (void)losses;
    (void)win_rate;
}
