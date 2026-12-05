/* Kelly criterion position sizing stub for paper KrakenBot */
/* Freestanding C11, no libc dependencies */

/* Compute the Kelly fraction given:
 *   win_prob   - probability of a winning trade (0.0 .. 1.0)
 *   win_payoff - average payoff of a winning trade (positive)
 *   loss_payoff- average loss magnitude of a losing trade (positive)
 *
 * Returns a fraction of capital to risk. Values are clamped to [0.0, 1.0].
 * This is a stub intended for paper trading only.
 */
static inline double kelly_fraction(double win_prob,
                                    double win_payoff,
                                    double loss_payoff)
{
    /* Guard against invalid inputs */
    if (win_prob <= 0.0 || win_prob >= 1.0) {
        return 0.0;
    }
    if (win_payoff <= 0.0 || loss_payoff <= 0.0) {
        return 0.0;
    }

    /* b = win payoff / loss payoff */
    double b = win_payoff / loss_payoff;
    /* Kelly formula: f* = (p*(b+1) - 1) / b */
    double f = (win_prob * (b + 1.0) - 1.0) / b;

    if (f < 0.0) {
        f = 0.0;
    } else if (f > 1.0) {
        f = 1.0;
    }
    return f;
}

/* Exported stub interface */
double krakenbot_kelly_position(double win_prob,
                                double win_payoff,
                                double loss_payoff)
{
    return kelly_fraction(win_prob, win_payoff, loss_payoff);
}

