static const struct { uint64_t steps; double dt; } seal_tv[] = {
	{ 1, 0.001 }, { 10, 0.01 }, { 100, 0.1 },
};
int seal_timestep_check(void) {
	for (size_t i = 0; i < 3; i++)
		if (seal_tv[i].dt != seal_tv[i].steps * 0.001) return 0;
	return 1;
}
