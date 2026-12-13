#include <stdint.h>

int harness_assert_gas_limit(uint64_t limit) {
	if (limit == 0 || limit > 30000000ULL)
		return 0;
	return 1;
}
