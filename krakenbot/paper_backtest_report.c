#include <stdint.h>

double expectancy(double win_rate, double avg_win, double avg_loss) {
    return (win_rate * avg_win) - ((1.0 - win_rate) * avg_loss);
}

void paper_krakenbot_backtest_report(double *trades, size_t n) {
    /* compute expectancy from paper trades */
    (void)trades; (void)n;
}
