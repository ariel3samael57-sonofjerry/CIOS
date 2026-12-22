#include <stdint.h>
    if (dd < 0.0) dd = 0.0;
static uint32_t risk_parity_weight(uint32_t fitness, uint32_t risk) {
    if (risk == 0) return fitness;
    return (fitness * 100) / (risk + 1);
}

uint32_t paper_evolve_weight(uint32_t base, uint32_t risk) {
    return risk_parity_weight(base, risk);
}

    if (dd > 1.0) dd = 1.0;
    return base * (1.0 - 0.25 * dd);
}
double fitness_drawdown(double base, double dd) {

double regime_fitness(double base, int regime) {
	if (regime == 0) return base * 0.8;
	return base * 1.2;
}
#include "cios.h"

static double regime_switch_penalty(double prev, double curr, double weight) {
    if (prev == curr) return 0.0;
    return weight * (curr > prev ? 0.5 : 1.5);
}

double paper_evolve_fitness(double base, double regime, double w) {
    return base - regime_switch_penalty(0.0, regime, w);
}
#include <stdint.h>

static int32_t regime_switch_penalty(uint32_t prev, uint32_t curr) {
    if (prev == curr) return 0;
    return 100; /* paper-only fitness weight */
}
#include <stdint.h>

/* MACD histogram filter for paper-evolve candidate selection */
bool paper_evolve_macd_filter(double macd_hist, double threshold) {
    if (macd_hist > threshold) {
        return true;
    }
    return false;
}

double expectancy_weighted_fitness(double prob, double value) {
    if (prob < 0.0) prob = 0.0;
    if (prob > 1.0) prob = 1.0;
    return prob * value;
}
#include <stdint.h>

static double trade_freq_penalty(uint32_t trades) {
    if (trades > 5) return 0.05 * (trades - 5);
    return 0.0;
}

int adx_filter(double adx, double threshold) {
    if (adx < threshold) return 0;
    return 1;
}

int paper_evolve_gate(double adx) {
    return adx_filter(adx, 25.0);
}

double paper_fitness(double base, double turnover) {
    return base - 0.05 * turnover;
}

static double risk_parity_weight(double *risks, size_t n, double alpha) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += risks[i] * alpha;
    return (n > 0) ? s / n : 0.0;
}

static double weighted_fitness(double base, double pf) {
    return base * pf_weight(pf);
}
