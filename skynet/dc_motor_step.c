#include <stdint.h>

void dc_motor_step(int32_t v, int32_t *pos) {
	if (!pos) return;
	*pos += v / 10;
}
