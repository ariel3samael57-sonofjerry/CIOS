#include <stdint.h>

double paper_drawdown_duration_penalty(double duration) {
    if (duration <= 0.0) return 0.0;
    return duration * 0.02;
}
