#include <stdint.h>

/* paper-only Kelly variant: f* = p - q/b , clamped [0,1] */
double kelly_paper(double p, double b) {
    if (p < 0.0 || p > 1.0 || b <= 0.0) return 0.0;
    double q = 1.0 - p;
    double f = p - q / b;
    return f < 0.0 ? 0.0 : (f > 1.0 ? 1.0 : f);
}
/* paper risk test: kelly fractional */
static double kelly_frac(double p, double b) {
    if (b <= 0.0 || p <= 0.0 || p >= 1.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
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
