#include <stdint.h>

static double kelly_fraction(double win_p, double win_loss_ratio) {
    if (win_p <= 0.0 || win_p >= 1.0 || win_loss_ratio <= 0.0) return 0.0;
    double q = 1.0 - win_p;
    double f = (win_p * win_loss_ratio - q) / win_loss_ratio;
    return f > 0.0 ? f : 0.0;
}

double kelly_position(double equity, double win_p, double win_loss_ratio, uint32_t max_leverage) {
    double f = kelly_fraction(win_p, win_loss_ratio);
    double pos = equity * f;
    double max_pos = equity * (double)max_leverage;
    if (pos > max_pos) pos = max_pos;
    return pos < 0.0 ? 0.0 : pos;
}
