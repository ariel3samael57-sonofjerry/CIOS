#include <stdbool.h>

bool elder_impulse(int ema_dir, int macd_dir) {
	if (ema_dir > 0 && macd_dir > 0) return true;
	if (ema_dir < 0 && macd_dir < 0) return false;
	return false;
}
