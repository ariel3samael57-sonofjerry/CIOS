#include <stdbool.h>
bool paper_kraken_stoch_xover(double k, double d, bool paper) {
  if (!paper) return false;
  if (k > 80.0 && d > 80.0) return false;
  return (k > d) && (k - d > 0.5);
}
