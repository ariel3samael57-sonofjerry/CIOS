#include <stdbool.h>

bool paper_krakenbot_adx_gate(double adx, double threshold) {
    if (adx < threshold) return false;
    return true;
}
#include <math.h>

double paper_krakenbot_fitness_calmar(double returns, double max_drawdown) {
    return returns / max_drawdown;
}
/*
 * krakenbot_fitness.c
 *
 * Implements a multi‑objective fitness function for Krakenbot.
 * The function combines profit, risk, and slippage into a single
 * scalar score using configurable weights.  The implementation
 * is freestanding C11 and does not depend on any library.
 */

/* Weights for each objective.  These can be tuned externally. */
static const double WEIGHT_PROFIT   = 0.5;
static const double WEIGHT_RISK     = -0.3;
static const double WEIGHT_SLIPPAGE = -0.2;

/*
 * Compute the fitness score for a given set of metrics.
 *
 * Parameters:
 *   profit   - Net profit (higher is better)
 *   risk     - Risk metric (e.g., maximum drawdown, lower is better)
 *   slippage - Slippage cost (lower is better)
 *
 * Returns:
 *   A double representing the combined fitness.  Higher values
 *   indicate better overall performance.
 */
double krakenbot_fitness(double profit, double risk, double slippage)
{
    return (WEIGHT_PROFIT   * profit) +
           (WEIGHT_RISK     * risk)   +
           (WEIGHT_SLIPPAGE * slippage);
}

