#include <stdint.h>

double euler_step(double y, double f, double dt) {
	return y + f * dt;
}
