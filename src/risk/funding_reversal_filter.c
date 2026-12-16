#include <stdbool.h>

bool funding_rate_reversal_filter(double rate, bool paper_mode) {
    if (!paper_mode) return false;
    return (rate < -0.0001) || (rate > 0.0001);
}
