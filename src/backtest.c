#include "bar.h"

int backtest_interval_supported(enum bar_interval i) {
	if (i == BAR_15M || i == BAR_1H) return 1;
	return 0;
}
