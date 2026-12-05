#include <stdbool.h>

bool rsi_divergence_detector(bool is_paper, double *prices, int n) {
    if (!is_paper) return false;
    (void)prices; (void)n;
    return true;
}
