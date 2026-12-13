static const struct { int64_t v; int ok; } tv[] = {
	{0,1},{1,1},{-1,0},{INT64_MAX,1},{INT64_MIN,0}
};
int run_range_tests(void) {
	for (size_t i=0;i<sizeof(tv)/sizeof(tv[0]);i++)
		if (range_checked(tv[i].v) != tv[i].ok) return 0;
	return 1;
}
