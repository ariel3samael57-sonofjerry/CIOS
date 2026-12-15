void smd_step(double *x, double *v, double k, double c, double m, double dt, double f) {
	double a = (f - k * (*x) - c * (*v)) / m;
	*v += a * dt;
	*x += *v * dt;
}
