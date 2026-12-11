#include <math.h>

void cov_aware_weights(double *w, const double *cov, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) {
        w[i] = 0.0;
        for (int j = 0; j < n; j++) w[i] += cov[i*n + j];
        if (w[i] < 0.0) w[i] = 0.0;
        s += w[i];
    }
    if (s > 0.0) for (int i = 0; i < n; i++) w[i] /= s;
    else for (int i = 0; i < n; i++) w[i] = 1.0 / n;
}
