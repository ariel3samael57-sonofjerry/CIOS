#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint64_t total_volume;
    uint64_t weighted_price_sum;
    int initialized;
} VwapSim;

void vwap_sim_init(VwapSim *sim) {
    sim->total_volume = 0;
    sim->weighted_price_sum = 0;
    sim->initialized = 1;
}

void vwap_sim_add_trade(VwapSim *sim, uint64_t price, uint64_t volume) {
    if (!sim->initialized) return;
    if (volume == 0) return;
    
    sim->total_volume += volume;
    sim->weighted_price_sum += price * volume;
}

uint64_t vwap_sim_get_price(const VwapSim *sim) {
    if (!sim->initialized || sim->total_volume == 0) return 0;
    return sim->weighted_price_sum / sim->total_volume;
}

void vwap_sim_reset(VwapSim *sim) {
    vwap_sim_init(sim);
}

int vwap_sim_within_risk_limit(const VwapSim *sim, uint64_t max_price) {
    if (!sim->initialized) return 0;
    if (sim->total_volume == 0) return 1;
    uint64_t current_vwap = vwap_sim_get_price(sim);
    return current_vwap <= max_price;
}

uint64_t vwap_sim_get_volume(const VwapSim *sim) {
    if (!sim->initialized) return 0;
    return sim->total_volume;
}
