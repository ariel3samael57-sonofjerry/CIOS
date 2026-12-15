/* paper slippage model edge-case vectors */
static const struct { long p; long v; long s; } slip_vec[] = {
	{0, 0, 0},
	{1000000, 1, 0},
	{1000000, 1000000000L, 999999},
	{-1, 1, -1},
	{1, -1, -1},
	{0, 1000000000L, 0},
};
