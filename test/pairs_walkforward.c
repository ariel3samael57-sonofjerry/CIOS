#include <stdint.h>

static int pairs_walkforward(const double *px, const double *py, int n, double thresh) {
    if (n < 2) return 0;
    double sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0;
    for (int i = 0; i < n; i++) {
        sumx += px[i]; sumy += py[i];
        sumxy += px[i]*py[i]; sumx2 += px[i]*px[i];
    }
    double beta = (n*sumxy - sumx*sumy) / (n*sumx2 - sumx*sumx);
    double spread = 0;
    for (int i = 0; i < n; i++) spread += px[i] - beta*py[i];
    return (spread / n > thresh) ? 1 : 0;
}
