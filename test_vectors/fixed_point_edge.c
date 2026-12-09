/* test vectors: fixed-point edge cases */
static const struct { int64_t a, b, add, sub, mul; } v[] = {
	{0, 0, 0, 0, 0},
	{INT64_MAX, 1, INT64_MAX, INT64_MAX-1, INT64_MAX},
	{INT64_MIN, -1, INT64_MIN, INT64_MIN+1, INT64_MIN},
	{1<<31, 1<<31, 1LL<<32, 0, 1LL<<62},
};
