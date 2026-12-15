static const struct { int num; const char *name; } skynet_syscall_vectors[] = {
	{0, "read"}, {1, "write"}, {2, "open"}, {3, "close"},
	{4, "mmap"}, {5, "munmap"}, {6, "ioctl"}, {7, "poll"},
	{-1, 0}
};
