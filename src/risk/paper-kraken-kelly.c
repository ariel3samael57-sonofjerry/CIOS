#include <stdint.h>

static double kelly_fraction(double win_prob, double odds_b) {
    double q = 1.0 - win_prob;
    if (odds_b <= 0.0) return 0.0;
    double f = (odds_b * win_prob - q) / odds_b;
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}
