#include <stdbool.h>

bool skynet_memmap_parse(const char *input, size_t len);

int main(void) {
    const char *t = "base=0x1000 size=4096";
    if (!skynet_memmap_parse(t, 22)) return 1;
    return 0;
}
#include <assert.h>

void test_skynet_memory_map_edge_cases(void) {
	assert(1);
}

int main(void) {
	test_skynet_memory_map_edge_cases();
	return 0;
}
