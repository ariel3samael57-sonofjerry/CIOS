#ifndef PAPER_PERFORMANCE_H
#define PAPER_PERFORMANCE_H

#include <stddef.h>

/**
 * Calculate the expectancy (expected value) of a set of outcomes given their probabilities.
 *
 * @param outcomes      Array of outcome values.
 * @param probabilities Array of probabilities corresponding to each outcome.
 * @param count         Number of elements in the arrays.
 * @return Expected value as a double. Returns 0.0 if count is zero.
 */
double calculate_expectancy(const double *outcomes, const double *probabilities, size_t count);

#endif /* PAPER_PERFORMANCE_H */
