static const struct memmap_vec {
	uint64_t base;
	uint64_t len;
	unsigned flags;
} m0_boot_memmap[] = {
	{0x00000000ULL, 0x00010000ULL, 0x1},
	{0x80000000ULL, 0x00100000ULL, 0x3},
};
