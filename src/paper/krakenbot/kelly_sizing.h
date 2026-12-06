/* src/paper/krakenbot/kelly_sizing.h - Kelly criterion position sizing
 * variants for the paper Kraken bot's simulated risk module. Paper only:
 * pure math on trade statistics; never touches orders, keys or the live
 * switch. Every result is a fraction of equity in [0, cap]. */
#ifndef PAPER_KRAKENBOT_KELLY_SIZING_H
#define PAPER_KRAKENBOT_KELLY_SIZING_H

#include <stddef.h>

/* Classic binary Kelly: f* = p - (1 - p) / b, b = avg_win / avg_loss.
 * Returns 0 for no edge or invalid input (p outside (0,1), non-positive
 * payoffs, non-finite values). Unclamped above (may exceed 1). */
double kelly_full(double p, double avg_win, double avg_loss);

/* Fractional Kelly (e.g. 0.5 = half Kelly) clamped to [0, cap]. */
double kelly_fractional(double p, double avg_win, double avg_loss, double fraction, double cap);

/* Kelly net of round-trip fees: payoffs are reduced by fee_rt (fraction of
 * notional) on wins and increased on losses before sizing. */
double kelly_after_fees(double p, double avg_win, double avg_loss, double fee_rt,
                        double fraction, double cap);

/* Estimate from a closed-trade return series (fractions, e.g. 0.012).
 * Uses a Bayesian-shrunk win rate (wins + 1) / (n + 2) so tiny samples
 * cannot produce aggressive sizing; returns 0 when n < min_trades or there
 * are no wins or no losses. */
double kelly_from_trades(const double *rets, size_t n, size_t min_trades,
                         double fraction, double cap);

/* Continuous (Gaussian) Kelly: f* = mu / sigma^2, clamped to [0, cap]
 * after multiplying by fraction. sigma <= 0 -> 0. */
double kelly_continuous(double mu, double sigma, double fraction, double cap);

/* Paper position notional: equity * fraction, never above max_pos_frac *
 * equity (the hard per-coin cap). Negative/invalid inputs -> 0. */
double kelly_position_notional(double equity, double kelly_frac, double max_pos_frac);

#endif
