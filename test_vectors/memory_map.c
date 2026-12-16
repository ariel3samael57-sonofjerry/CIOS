#include <stdint.h>
#include <stddef.h>

static const struct {
	uint64_t base;
	size_t len;
	int expected;
} memory_map_test_vectors[] = {
	{0x00000000, 0x100000, 1},
	{0x10000000, 0x200000, 1},
	{0xffffffffffffffff, 1, 0},
};
