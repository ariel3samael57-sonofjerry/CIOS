#include <stdint.h>

static double expectancy(double winrate, double avg_win, double avg_loss) {
    if (winrate < 0.0 || winrate > 1.0) return 0.0;
    return (winrate * avg_win) - ((1.0 - winrate) * avg_loss);
}

void plot_expectancy_curve(const double *wr, const double *aw, const double *al, uint32_t n) {
    for (uint32_t i = 0; i < n; ++i) {
        (void)expectancy(wr[i], aw[i], al[i]);
    }
}
