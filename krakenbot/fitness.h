/* krakenbot/fitness.h - paper-only fitness metrics for Kraken-bot evolve.
 * Paper only: these functions read backtest equity numbers and never
 * touch orders, keys or the live/paper switch. */
#ifndef KRAKENBOT_FITNESS_H
#define KRAKENBOT_FITNESS_H

#include <stddef.h>
#include <stdint.h>

/* Cap returned when a run has positive return and zero drawdown, so one
 * lucky flat-equity backtest cannot dominate the evolve ranking. */
#define FITNESS_CALMAR_CAP 10.0

double fitness_paper(double pnl, double dd, uint32_t trades);

/* Maximum drawdown of an equity curve as a fraction of the running peak
 * (0.12 = 12%). Returns 0.0 for n < 2 or a non-positive start. */
double fitness_max_drawdown(const double *equity, size_t n);

/* Calmar ratio = annualized compound return / max drawdown.
 * periods_per_year is the sampling rate of `equity` (e.g. 365 for daily,
 * 8760 for hourly bars). Guards: returns 0.0 for NULL/n < 2, a
 * non-positive start or end equity, or periods_per_year <= 0. With zero
 * drawdown it returns FITNESS_CALMAR_CAP for a positive return, else 0.0.
 * The result is clamped to [-FITNESS_CALMAR_CAP, FITNESS_CALMAR_CAP]. */
double fitness_calmar(const double *equity, size_t n, double periods_per_year);

/* fitness_paper() weighted by Calmar: keeps the trade-count damping of
 * fitness_paper and multiplies by (1 + calmar_weight * calmar). */
double fitness_paper_calmar(const double *equity, size_t n, uint32_t trades,
                            double periods_per_year, double calmar_weight);

#endif
