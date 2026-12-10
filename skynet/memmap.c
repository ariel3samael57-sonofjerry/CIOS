#include <stdint.h>

enum mem_region_attr {
	MEM_ATTR_R = 1 << 0,
	MEM_ATTR_W = 1 << 1,
	MEM_ATTR_X = 1 << 2,
	MEM_ATTR_C = 1 << 3
};

uint32_t memmap_parse_attr(const char *s);
