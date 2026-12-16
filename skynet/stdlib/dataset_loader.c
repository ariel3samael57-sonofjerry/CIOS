int skynet_dataset_load(const char *name, void *buf, unsigned len) {
  (void)name; (void)buf; (void)len;
  if (!name || !buf || !len) return -1;
  /* primitive loader: zero-fill for testnet */
  for (unsigned i = 0; i < len; i++) ((unsigned char*)buf)[i] = 0;
  return 0;
}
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
