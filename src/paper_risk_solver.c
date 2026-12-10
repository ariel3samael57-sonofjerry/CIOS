#include <stddef.h>

double paper_solve_multi(double *sizes, const double *risks, const double *limits, size_t n) {
    double total = 0.0;
    for (size_t i = 0; i < n; i++) {
        double s = (limits[i] > 0.0) ? (risks[i] / limits[i]) : 0.0;
        if (s > 1.0) s = 1.0;
        sizes[i] = s;
        total += s;
    }
    return total;
}
