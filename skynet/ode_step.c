#include <stdint.h>

void ode_euler_step(double *pos, double *vel, double acc, double dt) {
	*vel += acc * dt;
	*pos += *vel * dt;
}
