#include <stdint.h>

/* paper-only RSI divergence detector */
int detect_rsi_divergence(const double *rsi, const double *price, int n)
{
	if (n < 2)
		return 0;
	if (rsi[n-1] > rsi[n-2] && price[n-1] < price[n-2])
		return 1;
	if (rsi[n-1] < rsi[n-2] && price[n-1] > price[n-2])
		return -1;
	return 0;
}
