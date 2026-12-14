#include <stdint.h>

static float atr_mult(float atr, int paper) {
	if (!paper) return 1.0f;
	return 1.5f + (atr * 0.05f);
}
