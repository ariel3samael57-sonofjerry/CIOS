/* paper kraken fitness: max consecutive losses */
static int
max_consecutive_losses(const int *results, size_t n)
{
	int max = 0, cur = 0;
	for (size_t i = 0; i < n; ++i) {
		if (results[i] < 0) {
			if (++cur > max)
				max = cur;
		} else {
			cur = 0;
		}
	}
	return max;
}
