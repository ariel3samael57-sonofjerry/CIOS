#include <stdint.h>

static inline double
fitness_snr(uint64_t signal, uint64_t noise)
{
	return (double)signal / (double)(noise ? noise : 1);
}
