#include <stdbool.h>

bool confirm_pivot_reversal(int p_high, int p_low, int c_high, int c_low, int dir) {
	if (dir > 0) return c_high > p_high && c_low > p_low;
	return c_low < p_low && c_high < p_high;
}
