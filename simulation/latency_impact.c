#include <stdint.h>

static volatile uint64_t cache[8];

uint64_t simulate_hf_latency(uint64_t signal) {
    for (volatile int i = 0; i < 1024; i++) {}
    cache[0] = signal;
    return cache[0];
}
