#include <stdint.h>

static double paper_turnover_penalty(uint64_t turnover, uint64_t threshold) {
    if (turnover <= threshold) return 0.0;
    double excess = (double)(turnover - threshold);
    return excess * 0.001;
}
