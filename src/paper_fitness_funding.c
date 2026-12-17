#include <math.h>
double funding_zscore(double rate, double mean, double std) {
  if (std == 0.0) return 0.0;
  return (rate - mean) / std;
}
