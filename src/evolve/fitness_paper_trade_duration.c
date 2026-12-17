#include <stdint.h>

/* paper-only evolve fitness term: duration distribution */
static inline uint64_t fitness_paper_trade_duration(uint64_t dur, uint64_t mean, uint64_t var) {
    uint64_t d = dur > mean ? dur - mean : mean - dur;
    return (d * d) / (var ? var : 1);
}
