#include <stdint.h>

double expectancy(double win_rate, double avg_win, double loss_rate, double avg_loss) {
    if (win_rate < 0.0 || win_rate > 1.0 || loss_rate < 0.0 || loss_rate > 1.0) return 0.0;
    return (win_rate * avg_win) - (loss_rate * avg_loss);
}
