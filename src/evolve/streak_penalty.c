#include <stdint.h>

double evolve_streak_penalty(uint32_t consecutive_losses) {
    if (consecutive_losses == 0) return 0.0;
    return (double)consecutive_losses * 0.05;
}
