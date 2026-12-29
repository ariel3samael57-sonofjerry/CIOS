#include <stdint.h>

static uint64_t ram_budget = 6ULL * 1024 * 1024 * 1024;
static uint64_t current_rss = 0;

int admission_acquire(uint64_t need)
{
	if (current_rss + need > ram_budget)
		return 0;
	current_rss += need;
	return 1;
}

void admission_release(uint64_t used)
{
	if (used > current_rss)
		current_rss = 0;
	else
		current_rss -= used;
}
