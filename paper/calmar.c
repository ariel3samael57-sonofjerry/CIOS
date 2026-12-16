#include <stdint.h>

double calmar_ratio(double annual_return, double max_drawdown) {
	if (max_drawdown <= 0.0) return 0.0;
	return annual_return / max_drawdown;
}
double calmar_custom(double ret, double* dd_hist, int n, int win) {
  if (win <= 0 || n < win) return 0.0;
  double maxdd = 0.0;
  for (int i = n - win; i < n; ++i) if (dd_hist[i] > maxdd) maxdd = dd_hist[i];
  return maxdd == 0.0 ? 0.0 : ret / maxdd;
}
