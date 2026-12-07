static struct vfs_read_vec {
	const char *path;
	size_t off;
	size_t len;
	const char *exp;
} m3_vecs[] = {
	{"/m3", 0, 4, "data"},
	{0}
};
