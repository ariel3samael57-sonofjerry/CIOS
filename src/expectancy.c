#include <stddef.h>

double expectancy(double win_rate, double avg_win, double avg_loss) {
    return (win_rate * avg_win) - ((1.0 - win_rate) * avg_loss);
}

void expectancy_curve(const double *win_rates, const double *avg_wins,
                      const double *avg_losses, double *out, size_t n) {
    for (size_t i = 0; i < n; ++i) {
        out[i] = expectancy(win_rates[i], avg_wins[i], avg_losses[i]);
    }
}
