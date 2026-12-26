#include "fitness.h"

double fitness_vol_target(double realized_vol, double target_vol) {
    if (target_vol <= 0.0) return 0.0;
    double err = realized_vol - target_vol;
    return -err * err;
}
