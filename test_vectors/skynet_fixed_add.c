typedef int32_t fixed_t;
static const struct { fixed_t a, b, sum; } tv[] = {
	{0, 0, 0},
	{0x00010000, 0x00010000, 0x00020000},
	{0x0000FFFF, 0x00000001, 0x00010000},
	{-1, 1, 0},
};
