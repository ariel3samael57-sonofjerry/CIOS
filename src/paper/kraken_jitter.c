#include <stdint.h>

uint32_t kraken_sim_jitter(uint32_t base_us, uint32_t jitter_us, uint32_t *fill_rate_bp) {
    uint32_t lat = base_us + (jitter_us & 0xFF);
    if (lat > 5000) *fill_rate_bp = 8500;
    else if (lat > 2000) *fill_rate_bp = 9200;
    else *fill_rate_bp = 9800;
    return lat;
}
