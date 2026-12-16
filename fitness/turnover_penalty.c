#include "fitness.h"

double turnover_penalty(double turnover) {
    if (turnover < 0.0) turnover = 0.0;
    return 0.05 * turnover;
}
