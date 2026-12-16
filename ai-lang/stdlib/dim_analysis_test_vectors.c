static struct dim_test {
	const char *expr;
	int dims[3];
} dim_tests[] = {
	{"1+2", {0,0,0}},
	{"len*vel", {1,0,-1}},
	{0}
};
