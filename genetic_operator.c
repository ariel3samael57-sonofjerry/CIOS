#include <stddef.h>
#include <stdint.h>

/* Simple deterministic pseudo‑random generator for freestanding use */
static uint64_t lcg_state = 0xDEADBEEF12345678ULL;
static uint64_t lcg_next(void) {
    lcg_state = lcg_state * 6364136223846793005ULL + 1;
    return lcg_state;
}

/* Operator variants:
 * 0 – mutation: flip a single bit in parent1 to produce child.
 * 1 – crossover: single‑point copy from parent1 up to point, then parent2.
 */
void genetic_operator_variant(int variant,
                               const uint8_t *parent1,
                               const uint8_t *parent2,
                               uint8_t *child,
                               size_t len)
{
    if (len == 0) return;
    if (variant == 0) {
        /* Mutation: copy parent1 then flip one deterministic bit */
        for (size_t i = 0; i < len; ++i) child[i] = parent1[i];
        uint64_t r = lcg_next();
        size_t byte_idx = (size_t)(r % len);
        uint8_t bit_mask = (uint8_t)(1U << (r % 8));
        child[byte_idx] ^= bit_mask;
    } else {
        /* Crossover: deterministic cut point */
        size_t cut = (size_t)(lcg_next() % (len + 1));
        for (size_t i = 0; i < cut; ++i) child[i] = parent1[i];
        for (size_t i = cut; i < len; ++i) child[i] = parent2[i];
    }
}
