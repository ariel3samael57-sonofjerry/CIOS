#include <math.h>
#include <stdbool.h>

/*
 * Kelly criterion position sizing for paper trading.
 * 
 * Parameters:
 *   win_rate: Probability of winning (0.0 to 1.0)
 *   payoff_ratio: Average win / Average loss (must be > 0)
 *   bankroll: Current bankroll size (must be > 0)
 *
 * Returns:
 *   Optimal bet size in currency units.
 *   Returns 0.0 if inputs are invalid or edge is non-positive.
 */
double kelly_position_size(double win_rate, double payoff_ratio, double bankroll) {
    // Validate inputs
    if (win_rate < 0.0 || win_rate > 1.0) {
        return 0.0;
    }
    if (payoff_ratio <= 0.0) {
        return 0.0;
    }
    if (bankroll <= 0.0) {
        return 0.0;
    }

    // Calculate Kelly fraction
    // f* = (b*p - q) / b
    // where:
    //   b = payoff_ratio
    //   p = win_rate
    //   q = 1 - win_rate
    double b = payoff_ratio;
    double p = win_rate;
    double q = 1.0 - win_rate;

    double kelly_fraction = (b * p - q) / b;

    // If edge is non-positive, no bet
    if (kelly_fraction <= 0.0) {
        return 0.0;
    }

    // Cap at 100% of bankroll (shouldn't happen with valid inputs, but safe)
    if (kelly_fraction > 1.0) {
        kelly_fraction = 1.0;
    }

    return kelly_fraction * bankroll;
}
