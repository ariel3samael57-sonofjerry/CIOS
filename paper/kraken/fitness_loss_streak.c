#include <stdint.h>

int fitness_loss_streak_limit(uint32_t streak, uint32_t max) {
    if (streak > max) {
        return 0;
    }
    return 1;
}
