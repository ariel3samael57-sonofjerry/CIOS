#include <stdint.h>

static uint32_t fitness_grid[32][32];

void fitness_landscape_update(uint32_t x, uint32_t y, uint32_t score) {
    if (x < 32 && y < 32) fitness_grid[x][y] = score;
}

uint32_t fitness_landscape_peak(void) {
    uint32_t max = 0;
    for (uint32_t i = 0; i < 32; i++)
        for (uint32_t j = 0; j < 32; j++)
            if (fitness_grid[i][j] > max) max = fitness_grid[i][j];
    return max;
}
