#include <stdbool.h>

bool expectancy_gate(double win_rate, double avg_win, double avg_loss) {
    if (avg_loss <= 0.0) return false;
    double exp = win_rate * avg_win - (1.0 - win_rate) * avg_loss;
    return exp > 0.0;
}
