#include "evolve.h"

static uint32_t op_counts[8];

void track_operator_diversity(uint8_t op) {
    if (op < 8) op_counts[op]++;
}

uint32_t get_operator_diversity(uint8_t op) {
    return op < 8 ? op_counts[op] : 0;
}
