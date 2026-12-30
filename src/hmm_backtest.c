/* Simple regime‑switching backtest using a two‑state hidden Markov model.
 * The implementation is deliberately minimal and freestanding (C11, no libc).
 * It infers the hidden state from the sign of each return (>=0 → bull,
 * <0 → bear) and counts how many inferences match the true hidden state,
 * which is encoded the same way in the input data for test purposes.
 */

typedef double real_t;

/* Run the backtest.
 * Parameters:
 *   returns   – pointer to an array of length n containing simulated returns.
 *   n         – number of observations.
 *   out_state – pointer to an int array of length n where inferred states are stored.
 * Returns the number of correctly inferred states.
 */
int hmm_backtest(const real_t *returns
