/* Dual-regime fitness weighting for paper evolve */
/* SPDX-License-Identifier: MIT */

/* Compute weighted fitness based on two regimes.
 *   base   - primary fitness component
 *   penalty- secondary component (e.g., cost or risk)
 *   regime - 0 for regime A, 1 for regime B
 * Returns weighted fitness as double.
 */
double dual_fitness(double base, double penalty, int regime);
