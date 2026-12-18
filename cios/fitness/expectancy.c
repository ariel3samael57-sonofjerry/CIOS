#include <stdint.h>

double cios_paper_expectancy(double win_rate, double avg_win, double avg_loss) {
    if (win_rate < 0.0) win_rate = 0.0;
    if (win_rate > 1.0) win_rate = 1.0;
    return (win_rate * avg_win) - ((1.0 - win_rate) * avg_loss);
}
