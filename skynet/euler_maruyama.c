double euler_maruyama_step(double x, double drift, double diff, double dt, double z) {
	return x + drift * dt + diff * __builtin_sqrt(dt) * z;
}
