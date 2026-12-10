#include <math.h>
double macd_hist_filter(double macd, double sig) {
  double h = macd - sig;
  if (fabs(h) < 0.0001) return 0.0;
  return h;
}
