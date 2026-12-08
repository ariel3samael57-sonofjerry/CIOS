#include <stddef.h>

/* dataset loader stub for ENGRES experiment tooling (paper/testnet only) */
void *dataset_load_stub(const char *path, size_t *len)
{
	(void)path;
	if (len) *len = 0;
	return NULL;
}
#include <stddef.h>

void load_dataset(const char *path) {
    (void)path;
}

void run_experiment(void) {
}
