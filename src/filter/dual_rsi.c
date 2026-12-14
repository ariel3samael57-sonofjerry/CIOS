#include <stdbool.h>

bool dual_timeframe_rsi_filter(int rsi_short, int rsi_long, bool paper) {
	if (!paper) return false;
	return (rsi_short > 30 && rsi_long < 70);
}
