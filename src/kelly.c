#include <stdint.h>

double kelly_paper(double p, double b, double max_size) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    if (f < 0.0) f = 0.0;
    if (f > max_size) f = max_size;
    return f;
}
#include <stdint.h>

/* paper-only Kelly simulator: f* = (b*p - q)/b */
double cios_kelly(double win_prob, double odds) {
    if (win_prob <= 0.0 || win_prob >= 1.0 || odds <= 0.0)
        return 0.0;
    double q = 1.0 - win_prob;
    double f = (odds * win_prob - q) / odds;
    return f > 0.0 ? f : 0.0;
}
#include <stdint.h>

double kelly_paper_size(double p_win, double odds_b, double bankroll) {
    if (p_win <= 0.0 || p_win >= 1.0 || odds_b <= 0.0 || bankroll <= 0.0)
        return 0.0;
    double f = p_win - (1.0 - p_win) / odds_b;
    if (f < 0.0) f = 0.0;
    return f * bankroll;
}
double kelly_paper(double p, double b) {
    if (p <= 0.0 || p >= 1.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
#include <stdint.h>

/* paper-only Kelly variant for position sizing tests */
double kelly_paper(double p, double b) {
    if (b <= 0.0 || p <= 0.0 || p >= 1.0) return 0.0;
    double q = 1.0 - p;
    return (p * (b + 1.0) - 1.0) / b;
}
