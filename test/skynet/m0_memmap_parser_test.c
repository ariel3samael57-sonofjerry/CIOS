#include <stdint.h>
#include <assert.h>

extern int parse_memory_map(uint64_t *entries, int max);

int main(void) {
	uint64_t entries[4];
	int n = parse_memory_map(entries, 4);
	assert(n > 0 && n <= 4);
	return 0;
}
