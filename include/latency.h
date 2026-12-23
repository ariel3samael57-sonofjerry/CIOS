#ifndef LATENCY_H
#define LATENCY_H
#include <stdint.h>
/* Simulate random latency between min_us and max_us microseconds.
 * `seed` points to a 64-bit state used for a simple LCG; the caller must
 * retain the state between calls.
 */
void simulate_latency(uint64_t *seed, uint32_t min_us, uint32_t max_us);
#endif /* LATENCY_H */
