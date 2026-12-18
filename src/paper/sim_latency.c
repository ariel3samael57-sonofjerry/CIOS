#include <stdint.h>

uint64_t paper_apply_latency(uint64_t base_fill, uint64_t latency_ns) {
    if (latency_ns > 1000000000ULL) latency_ns = 1000000000ULL;
    return base_fill - (base_fill * latency_ns / 10000000000ULL);
}
