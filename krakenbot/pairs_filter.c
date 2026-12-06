#include <stdint.h>

/* paper-only cointegration filter; no mainnet, no keys */
int32_t cios_pairs_cointegrate(const double *x, const double *y, size_t n) {
    if (n < 2) return 0;
    double sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
    for (size_t i = 0; i < n; i++) {
        sumx += x[i]; sumy += y[i];
        sumxy += x[i]*y[i]; sumx2 += x[i]*x[i];
    }
    double beta = (n*sumxy - sumx*sumy) / (n*sumx2 - sumx*sumx);
    double resid = 0;
    for (size_t i = 0; i < n; i++) {
        double e = y[i] - beta*x[i];
        resid += e*e;
    }
    return (resid < (n*0.01)) ? 1 : 0; /* placeholder threshold */
}
