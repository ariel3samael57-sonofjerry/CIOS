#include <stddef.h>

struct recon_dataset {
	const char *meta;
};

static struct recon_dataset ds;

struct recon_dataset *recon_load_dataset(const char *path)
{
	(void)path;
	ds.meta = "experiment";
	return &ds;
}
