#include <stdint.h>

typedef int32_t fixed_t;

static const struct { fixed_t a, b, sum, prod; } v[] = {
	{0x00010000, 0x00020000, 0x00030000, 0x00020000},
	{0x0000C000, 0x00008000, 0x00014000, 0x00006000},
};
