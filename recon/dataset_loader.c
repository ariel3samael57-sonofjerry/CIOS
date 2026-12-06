#include <stddef.h>

/* dataset loader stub for experiment tooling */
int recon_load_dataset(const char *path, void *buf, size_t len) {
	(void)path;
	(void)buf;
	(void)len;
	return 0;
}
#include <stddef.h>

void *recon_load_dataset(const char *path) {
    (void)path;
    return NULL;
}
