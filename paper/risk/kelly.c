#include <stdint.h>

/* paper-only Kelly stub; no live sizing */
double kelly_fraction(double p_win, double odds_b)
{
    if (p_win <= 0.0 || p_win >= 1.0 || odds_b <= 0.0)
        return 0.0;
    return (odds_b * p_win - (1.0 - p_win)) / odds_b;
}
