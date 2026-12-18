#include <stdint.h>

static const struct {
	uint64_t num;
	uint64_t arg0;
	uint64_t arg1;
} skynet_syscall_vectors[] = {
	{0, 0, 0},
	{1, 42, 0},
	{2, 0, 0},
};
