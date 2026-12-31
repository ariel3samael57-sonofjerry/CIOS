#ifndef GENETIC_OPERATOR_H
#define GENETIC_OPERATOR_H

#include <stddef.h>
#include <stdint.h>

/* Apply a genetic operator variant.
 * variant: 0 = mutation, 1 = crossover.
 * parent1, parent2: input buffers (parent2 may be NULL for mutation).
 * child: output buffer, must have space for len bytes.
 * len: length of buffers.
 */
void genetic_operator_variant(int variant,
                               const uint8_t *parent1,
                               const uint8_t *parent2,
                               uint8_t *child,
                               size_t len);

#endif /* GENETIC_OPERATOR_H */
