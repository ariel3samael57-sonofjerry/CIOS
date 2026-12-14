/* basic fixed-point sqrt test vectors */
static const struct { int32_t in; int32_t out; } sqrt_vec[] = {
	{0, 0}, {1, 1}, {4, 2}, {9, 3}, {16, 4},
	{25, 5}, {100, 10}, {10000, 100},
};
