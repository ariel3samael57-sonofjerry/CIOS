static const struct { uint64_t input; uint64_t state; } tv[] = {
	{0, 0}, {1, 1}, {2, 3}, {3, 6}
};
static int run_tv(void) {
	for (size_t i = 0; i < 4; i++) if (tv[i].state != tv[i].input*(tv[i].input+1)/2) return 0;
	return 1;
}
