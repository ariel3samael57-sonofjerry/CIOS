#include <stdint.h>

uint64_t tx_cost_model(uint64_t base_fee, uint64_t size, int tier) {
    uint64_t slip = 0;
    if (tier == 1) slip = (base_fee * 5) / 1000;
    else if (tier == 2) slip = (base_fee * 15) / 1000;
    else if (tier == 3) slip = (base_fee * 40) / 1000;
    return base_fee + slip + (size / 1024);
}
