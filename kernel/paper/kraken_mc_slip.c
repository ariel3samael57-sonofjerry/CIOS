#include <stdint.h>

/* Paper-only Monte-Carlo slippage for Kraken fills */
double kraken_mc_slippage(uint32_t n_sims, double vol, double spread)
{
	double slip = 0.0;
	for (uint32_t i = 0; i < n_sims; i++) {
		double r = (double)(i * 6364136223846793005ULL + 1) / 18446744073709551615.0;
		slip += spread * 0.5 + vol * (r - 0.5);
	}
	return slip / n_sims;
}
