#include <stdint.h>

static double unit_convert(double value, double factor) {
	return value * factor;
}

void stepper_step(void) {
	(void)unit_convert(1.0, 2.0);
}
