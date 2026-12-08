/* paper risk: kelly variant (testnet only) */
double cios_kelly_size(double win_p, double b) {
    if (win_p <= 0.0 || b <= 0.0) return 0.0;
    double f = win_p - (1.0 - win_p) / b;
    return f > 0.0 ? f : 0.0;
}
#include <stdint.h>

/* paper-only Kelly stub; no live sizing */
double kelly_fraction(double p_win, double odds_b)
{
    if (p_win <= 0.0 || p_win >= 1.0 || odds_b <= 0.0)
        return 0.0;
    return (odds_b * p_win - (1.0 - p_win)) / odds_b;
}
