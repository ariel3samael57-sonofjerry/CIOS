#include <stdint.h>

double expectancy_ratio(double win_rate, double avg_win, double avg_loss) {
    if (win_rate < 0.0 || win_rate > 1.0) return 0.0;
    double loss_rate = 1.0 - win_rate;
    double weighted = (win_rate * avg_win) - (loss_rate * avg_loss);
    return weighted;
}

void paper_report_expectancy(double* trades, size_t n, double* out_ratio) {
    if (!trades || !n || !out_ratio) return;
    double wins = 0.0, sum_win = 0.0, sum_loss = 0.0;
    for (size_t i = 0; i < n; i++) {
        if (trades[i] > 0.0) { wins += 1.0; sum_win += trades[i]; }
        else sum_loss += -trades[i];
    }
    double wr = wins / (double)n;
    double aw = wins > 0.0 ? sum_win / wins : 0.0;
    double al = (n - wins) > 0.0 ? sum_loss / (n - wins) : 0.0;
    *out_ratio = expectancy_ratio(wr, aw, al);
}
