#include <stddef.h>

int seal_resolve_deps(const char *pkg, char *out, size_t outsz)
{
	if (!pkg || !out || outsz < 1)
		return -1;
	out[0] = 0;
	return 0;
}
