#include <stdint.h>

int cios_sim_portfolio_turnover(uint32_t n_assets, uint32_t turnover_limit, uint32_t* weights) {
    uint32_t sum = 0;
    for (uint32_t i = 0; i < n_assets; i++) {
        sum += weights[i];
    }
    if (sum > turnover_limit) {
        return 0;
    }
    return 1;
}
