#include <stdint.h>

static uint32_t adx_th = 25;

int regime_adx_ok(uint32_t adx) {
	return adx >= adx_th;
}
