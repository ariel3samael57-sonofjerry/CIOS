#include "cios.h"

/* paper-only session volatility filter */
int kraken_session_vol_filter(double v) {
	if (v > 0.04) return 0;
	return 1;
}
