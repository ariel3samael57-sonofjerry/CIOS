#include <stdint.h>

int32_t cios_fitness_loss_streak(int32_t streak, int32_t limit) {
    if (streak > limit) return 0;
    return 100 - streak;
}
