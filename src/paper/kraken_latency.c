#include <stdint.h>

/* Paper Kraken latency impact on fills */
uint64_t kraken_paper_fill_latency(uint64_t base_fill_ns, uint64_t net_latency_ns, uint64_t jitter_ns) {
    if (net_latency_ns > 1000000000ULL) net_latency_ns = 1000000000ULL;
    uint64_t impact = base_fill_ns + net_latency_ns + (jitter_ns & 0xFFFF);
    return impact > base_fill_ns ? impact : base_fill_ns;
}
