#include <stdint.h>
double cios_kelly(double p, double b) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double q = 1.0 - p;
    double f = (b * p - q) / b;
    return f > 0.0 ? f : 0.0;
}

/* paper-only Kelly variant for position sizing */
double cios_kelly_paper(double win_prob, double odds_b) {
    if (win_prob <= 0.0 || odds_b <= 0.0) return 0.0;
    double f = win_prob - (1.0 - win_prob) / odds_b;
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}
