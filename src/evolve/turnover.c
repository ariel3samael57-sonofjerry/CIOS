#include <stdint.h>

uint32_t fitness_turnover_penalty(uint32_t turnover) {
    if (turnover > 5) return turnover * 3;
    return 0;
}
