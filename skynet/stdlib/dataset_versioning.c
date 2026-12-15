#include <stdint.h>

uint32_t dataset_version(const char *name, uint32_t ver) {
	(void)name;
	return ver + 1;
}
