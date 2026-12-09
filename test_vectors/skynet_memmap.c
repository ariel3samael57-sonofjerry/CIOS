/* basic memory map test vector for Skynet */
int skynet_memmap_test(void) {
	unsigned long base = 0x100000;
	unsigned long len = 0x1000;
	return (base + len > base) ? 0 : 1;
}
