/* ## Kelly Criterion Position Sizing Calculator
 *
 * This module provides a single function to compute the optimal fractional
 * exposure per trade using the Kelly formula. It is intended for paper
 * simulation only and must not be used in live trading. The function
 * assumes a binary outcome per trade: a win with probability `win_prob`
 * yielding a profit of `win_payoff` per unit stake, and a loss with
 * probability `1 - win_prob` incurring a loss of `loss_payoff` per unit
 * stake. Both payoff values are expressed as positive numbers.
 *
 * The Kelly fraction is calculated as:
 *
 *   f = (p*(b+1) - 1) / b
 *
 * where `p` is the win probability and `b` is the net odds
 * (`win_payoff / loss_payoff`). The result is clamped to the range [0, 1].
 *
 * The implementation is deliberately simple, uses only the C11 standard
 * library, and contains no external dependencies. It is safe for inclusion
 * in the freestanding kernel because it does not rely on libc functions.
 */

#include <stddef.h>

/* Compute Kelly optimal fraction.
 * Parameters:
 *   win_prob   - probability of a winning trade (0.0 .. 1.0)
 *   win_payoff - profit per unit stake on a win (positive)
 *   loss_payoff- loss per unit stake on a loss (positive)
 * Returns:
 *   Fraction of equity to risk, clamped to [0.0, 1.0].
 *   Returns 0.0 if inputs are invalid.
 */
static double kelly_fraction(double win_prob, double win_payoff, double loss_payoff)
{
    if (win_prob <= 0.0 || win_prob >= 1.0)
        return 0.0;
    if (win_payoff <= 0.0 || loss_payoff <= 0.0)
        return 0.0;

    double b = win_payoff / loss_payoff;
    double f = (win_prob * (b + 1.0) - 1.0) / b;

    if (
