#include <stdint.h>

struct dataset_version {
    uint64_t id;
    const char *hash;
};

static struct dataset_version versions[4];
static int vcount;

int dataset_version_load(const char *path, struct dataset_version *out)
{
    if (!path || !out || vcount >= 4)
        return -1;
    versions[vcount].id = vcount + 1;
    versions[vcount].hash = path;
    *out = versions[vcount];
    vcount++;
    return 0;
}
