/* risk_of_ruin.c
 * Paper‑only estimator of capital depletion probability.
 * Implements the classic gambler's ruin formula for unit bets.
 *   P_ruin = (q/p) ^ C   if p > q
 *   P_ruin = 1.0         otherwise
 * where:
 *   p = win probability per bet (0 < p < 1)
 *   q = 1 - p
 *   C = initial capital expressed in bet units (unsigned integer)
 *
 * The function is freestanding C11, no libc dependencies.
 */

/* Compute (q/p) ^ C using repeated multiplication.
 * Returns a double in [0,1].
 */
double risk_of_ruin(unsigned long long capital, double win_prob)
{
    if (win_prob <= 0.0 || win_prob >= 1.0) {
        return 1.0;
    }
    double q = 1.0 - win_prob;
    if (win_prob <= q) {
        return 1.0;
    }
    double ratio = q / win_prob;
    double prob = 1.0;
    for (unsigned long long i = 0; i < capital; ++i) {
        prob *= ratio;
        if (prob <= 0.0) {
            return 0.0;
        }
    }
    return prob;
}

