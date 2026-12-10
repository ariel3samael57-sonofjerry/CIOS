#include <stdint.h>

/* paper-only Kelly variant for position sizing */
double cios_kelly_paper(double win_prob, double odds_b) {
    if (win_prob <= 0.0 || odds_b <= 0.0) return 0.0;
    double f = win_prob - (1.0 - win_prob) / odds_b;
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}
