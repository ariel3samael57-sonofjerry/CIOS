#include <stdbool.h>

/* paper-only pivot point reversal filter */
bool pivot_reversal_filter(bool is_paper, int pivot, int prev_close) {
    if (!is_paper) return false;
    if (pivot <= 0 || prev_close <= 0) return false;
    return (prev_close > pivot);
}
