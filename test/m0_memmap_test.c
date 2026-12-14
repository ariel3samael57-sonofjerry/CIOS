bool m0_memmap_test(void) {
	unsigned long base = 0x100000;
	unsigned long size = 0x100000;
	return (base + size) > base;
}
