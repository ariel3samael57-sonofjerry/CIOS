#include <stddef.h>

/* Compute position size using Kelly criterion with volatility‑adjusted leverage.
 *
 * Parameters:
 *   win_prob   - probability of a winning trade (0.0 .. 1.0)
 *   win_avg    - average profit per winning trade (positive)
 *   loss_avg   - average loss per losing trade (positive magnitude)
 *   volatility - recent price volatility (standard deviation, >0)
 *   max_leverage - maximum allowed leverage (>=1)
 *
 * Returns:
 *   Position size as a fraction of equity (0.0 .. max_leverage).
 *   Values are clamped to [0, max_leverage].
 *
 * The classic Kelly fraction is:
 *   f* = (p * b - q) / b^2
 * where b = win_avg / loss_avg, p = win_prob, q = 1-p.
 * We then scale by volatility to reduce exposure when volatility is high.
 */
double kelly_position_size(double win_prob,
                           double win_avg,
                           double loss_avg,
                           double volatility,
                           double max_leverage)
{
    if (win_prob <= 0.0 || win_prob >= 1.0 ||
        win_avg <= 0.0 || loss_avg <= 0.0 ||
        volatility <= 0.0 || max_leverage <= 0.0) {
        return 0.0;
    }

    double b = win_avg / loss_avg;
    double kelly_frac = (win_prob * b - (1.0 - win_prob)) / (b * b);

    if (kelly_frac <= 0.0) {
        return 0.0;
    }

    /* Volatility‑adjusted leverage: higher volatility reduces effective leverage. */
    double vol_factor = 1.0 / volatility;          /* simple inverse relationship */
    double adjusted = kelly_frac * max_leverage * vol_factor;

    if (adjusted > max_leverage) {
        adjusted = max_leverage;
    }
    return adjusted;
}

/* Export symbol for external linkage in freestanding builds. */
__attribute__((visibility("default")))
double kelly_position_size_export(double win_prob,
                                   double win_avg,
                                   double loss_avg,
                                   double volatility,
                                   double max_leverage);

double kelly_position_size_export(double win_prob,
                                   double win_avg,
                                   double loss_avg,
                                   double volatility,
                                   double max_leverage)
{
    return kelly_position_size(win_prob, win_avg, loss_avg, volatility, max_leverage);
}

