#include <stdint.h>

static int64_t obv_update(int64_t prev, int64_t vol, int delta) {
	if (delta > 0) return prev + vol;
	if (delta < 0) return prev - vol;
	return prev;
}
