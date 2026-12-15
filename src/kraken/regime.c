#include <stdint.h>

uint32_t kraken_fitness_weight(uint32_t regime, uint32_t stability) {
    if (stability == 0) return 0;
    return (regime * 100) / stability;
}
