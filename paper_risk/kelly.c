#include <stdint.h>

/* paper-only Kelly variant for risk module */
double kelly_position_sizing(double win_prob, double odds) {
    if (win_prob <= 0.0 || odds <= 0.0) return 0.0;
    return win_prob - (1.0 - win_prob) / odds;
}
