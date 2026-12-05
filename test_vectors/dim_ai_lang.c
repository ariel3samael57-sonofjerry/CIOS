static struct dim_test {
	const char *expr;
	int dim[3];
} const dim_ai_tests[] = {
	{"len + mass", {0}},
	{"vel * time", {1,0,0}},
	{0}
};
