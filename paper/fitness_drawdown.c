#include "fitness.h"

double drawdown_duration_penalty(double duration) {
    if (duration < 0.0) duration = 0.0;
    return duration * 0.05;
}
