#include <assert.h>
#include <stdint.h>

struct mem_map { uint64_t base, len; uint32_t type; };

static int parse_memmap(const void *buf, size_t len, struct mem_map *out)
{
	(void)buf; (void)len; (void)out; return 0;
}

int main(void)
{
	assert(parse_memmap(NULL, 0, NULL) == 0);
	return 0;
}
