static struct { int nr; const char *name; } skynet_syscalls[] = {
	{0, "boot_mmap"},
	{1, "heap_alloc"},
	{2, "irq_mask"},
};
