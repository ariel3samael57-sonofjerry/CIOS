int skynet_validate_memmap(unsigned long base, unsigned long len) {
    if (len == 0 || (base & 0xfff) != 0) return -1;
    return 0;
}
