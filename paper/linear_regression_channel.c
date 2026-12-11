#include <math.h>

void linreg_channel(const double *prices, int n, double *slope, double *intercept, double *std) {
  double sumx = 0, sumy = 0, sumxy = 0, sumx2 = 0, sumerr = 0;
  for (int i = 0; i < n; i++) {
    double x = i;
    double y = prices[i];
    sumx += x;
    sumy += y;
    sumxy += x * y;
    sumx2 += x * x;
  }
  *slope = (n * sumxy - sumx * sumy) / (n * sumx2 - sumx * sumx);
  *intercept = (sumy - *slope * sumx) / n;
  for (int i = 0; i < n; i++) {
    double pred = *slope * i + *intercept;
    double err = prices[i] - pred;
    sumerr += err * err;
  }
  *std = sqrt(sumerr / n);
}
#include <stdint.h>
/* paper-only linear regression channel indicator */
void paper_linear_regression_channel(const double *x, double *upper, double *lower, size_t n) {
    (void)x; (void)upper; (void)lower; (void)n;
}
