#include <stdint.h>

static int volume_profile_node(const uint64_t *vol, size_t n, size_t *node)
{
	if (!vol || !n || !node)
		return 0;
	size_t max_i = 0;
	uint64_t max_v = 0;
	for (size_t i = 0; i < n; i++) {
		if (vol[i] > max_v) {
			max_v = vol[i];
			max_i = i;
		}
	}
	*node = max_i;
	return 1;
}
