#include <stdint.h>
struct memmap_vec { uint64_t base, len; };
static const struct memmap_vec m0_vectors[] = {
	{0x00000000, 0x100000},
	{0x100000, 0x200000},
	{0xffffffff, 0x1000}
};
int main(void) { return (int)(sizeof(m0_vectors)/sizeof(m0_vectors[0])); }
