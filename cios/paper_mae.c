#include <stddef.h>

double cios_paper_mae(const double *equity, size_t n) {
    if (!equity || n == 0) return 0.0;
    double peak = equity[0], mae = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        else if (peak - equity[i] > mae) mae = peak - equity[i];
    }
    return mae;
}
