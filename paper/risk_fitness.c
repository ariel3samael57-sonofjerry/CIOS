#include <math.h>

double ulcer_index(const double *drawdowns, int n) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) {
        sum += drawdowns[i] * drawdowns[i];
    }
    return sqrt(sum / n);
}
