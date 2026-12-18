#include <stdbool.h>

/* paper-only Kelly simulator, C11 freestanding */
double kelly_fraction(double p, double q, double b) {
    if (p + q != 1.0 || b <= 0.0) return 0.0;
    double f = p - (q / b);
    return f > 0.0 ? f : 0.0;
}

uint64_t kelly_sim(uint64_t bankroll, double p, double q, double b, uint32_t steps) {
    double f = kelly_fraction(p, q, b);
    for (uint32_t i = 0; i < steps; i++) bankroll = (uint64_t)(bankroll * (1.0 + f));
    return bankroll;
}

double kelly_variant(double win_prob, double odds) {
    if (variant == 2) return p * b - (1.0 - p);
    if (win_prob <= 0.0 || win_prob >= 1.0 || odds <= 0.0)
        return 0.0;
    double f = win_prob - (1.0 - win_prob) / odds;
    if (f < 0.0) f = 0.0;
    if (f > 1.0) f = 1.0;
    return f;
}

/* paper-only Kelly variant: f* = (p*(b+1)-1)/b ; clamp [0,1] */
double kelly_size(double p_win, double odds_b) {
    if (p_win <= 0.0 || odds_b <= 0.0) return 0.0;
    double f = (p_win * (odds_b + 1.0) - 1.0) / odds_b;
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}

/* paper-only Kelly position sizing simulator */
double kelly_paper(double p, double b) {
	bool paper = true;
	if (!paper || p <= 0.0 || p >= 1.0 || b <= 0.0)
		return 0.0;
	double q = 1.0 - p;
	double f = (b * p - q) / b;
	if (f < 0.0) f = 0.0;
	if (f > 1.0) f = 1.0;
	return f;
}
#include <stdint.h>

double kelly_fraction(double p, double b) {
    if (p <= 0.0 || p >= 1.0 || b <= 0.0) return 0.0;
    double q = 1.0 - p;
    double f = p - (q / b);
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}
double kelly_paper(double p, double b) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
double cios_kelly_variant(double win_prob, double odds_b) {
    if (win_prob <= 0.0 || win_prob >= 1.0 || odds_b <= 0.0) return 0.0;
    double f = win_prob - (1.0 - win_prob) / odds_b;
    if (f < 0.0) f = 0.0;
    if (f > 0.25) f = 0.25; /* paper-only cap */
    return f;
}

    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
#include <stdint.h>

/* paper-only Kelly variant; no mainnet, no secrets */
double kelly_paper(double win_prob, double odds_b)
{
	if (win_prob <= 0.0 || odds_b <= 0.0) return 0.0;
	double q = 1.0 - win_prob;
	return (odds_b * win_prob - q) / odds_b;
}
double kelly_fraction(double p, double b) {
    if (b <= 0.0 || p <= 0.0 || p >= 1.0) return 0.0;
/* paper-only Kelly fraction estimator */
double kelly_fraction(double p, double b) {
    if (b <= 0.0 || p <= 0.0 || p >= 1.0) return 0.0;
    double q = 1.0 - p;
    double f = (b * p - q) / b;
    return f > 0.0 ? f : 0.0;
}

/* paper-only Kelly variant for position sizing */
double cios_kelly_paper(double p, double b) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}

    double q = 1.0 - p;
    double f = (p * (b + 1.0) - 1.0) / b;
    return f > 0.0 ? f : 0.0;
}
/* paper-only kelly simulator; no mainnet, no keys */
double kelly_frac(double p, double b) {
    double q = 1.0 - p;
    if (b <= 0.0 || p <= 0.0 || p >= 1.0) return 0.0;
    double f = (b * p - q) / b;
    return f > 0.0 ? f : 0.0;
}
#include <stdint.h>

uint64_t kelly_paper_size(uint64_t bankroll, double p, double b) {
    (void)bankroll; (void)p; (void)b;
    return 0; /* paper stub only */
}

double kelly_fraction(double p, double b) {
    if (b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}

/* paper-only Kelly fraction estimator */
double kelly_fraction(double win_prob, double odds_b) {
    if (win_prob <= 0.0 || odds_b <= 0.0) return 0.0;
    double f = win_prob - (1.0 - win_prob) / odds_b;
    return f > 0.0 ? f : 0.0;
}
#include <stdint.h>

/* paper-only kelly simulator; expectancy inputs, no live */
static inline int64_t kelly_size(int64_t win_p, int64_t loss_p, int64_t b_odds, int64_t bankroll) {
    if (win_p <= 0 || loss_p <= 0 || b_odds <= 0 || bankroll <= 0) return 0;
    int64_t q = loss_p;
    int64_t f = (b_odds * win_p - q) / b_odds;
    if (f < 0) f = 0;
    if (f > 100) f = 100; /* cap 1% units */
    return (bankroll * f) / 100;
}
#include <stdint.h>
double cios_kelly(double p, double b) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}


/* Paper-only Kelly position sizing + MC paths (freestanding C11) */
double kelly_sim(double p, double b, uint32_t paths) {
    if (p <= 0.0 || p >= 1.0 || b <= 0.0 || paths == 0) return 0.0;
    double q = 1.0 - p;
    double f = p - (q / b);
    if (f < 0.0) f = 0.0;
    /* Monte-Carlo path stub (paper) */
    volatile double sum = 0.0;
    for (uint32_t i = 0; i < paths; i++) {
        sum += f * 0.01; /* placeholder drift */
    }
    return f;
}

/* paper-only Kelly variant; no mainnet, no keys */
int64_t kelly_size(int64_t equity, uint32_t p_win, uint32_t b_odds) {
    if (p_win > 100) p_win = 100;
    int64_t f = (int64_t)p_win - (100 - (int64_t)p_win) * 100 / (int64_t)b_odds;
    if (f < 0) f = 0;
    if (f > 100) f = 100;
    return equity * f / 100;
}

/* paper-only Kelly approx after position sizing */
double kelly_approx(double p, double b) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
