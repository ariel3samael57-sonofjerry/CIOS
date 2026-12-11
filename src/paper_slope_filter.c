#include <stddef.h>

double paper_slope_filter(const double *prices, size_t len) {
    if (len < 2) return 0.0;
    double sumx = 0.0, sumy = 0.0, sumxy = 0.0, sumx2 = 0.0;
    for (size_t i = 0; i < len; i++) {
        double x = (double)i;
        double y = prices[i];
        sumx += x;
        sumy += y;
        sumxy += x * y;
        sumx2 += x * x;
    }
    double denom = len * sumx2 - sumx * sumx;
    if (denom == 0.0) return 0.0;
    return (len * sumxy - sumx * sumy) / denom;
}
