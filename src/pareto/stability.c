#include <math.h>
#include "archive.h"

double pareto_stability(const struct archive *a) {
    if (!a || a->n < 2) return 0.0;
    double m = 0.0, v = 0.0;
    for (size_t i = 0; i < a->n; i++) m += a->fit[i];
    m /= a->n;
    for (size_t i = 0; i < a->n; i++) v += (a->fit[i] - m) * (a->fit[i] - m);
    return sqrt(v / (a->n - 1));
}
