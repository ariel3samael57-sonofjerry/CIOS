/* dataset loader stub (Skynet stdlib) */
void dataset_load(const char *path) {
void *dataset_load(const char *name, size_t *out_len)
{
	if (out_len)
		*out_len = 0;
	return NULL;
}

    (void)path;
}
