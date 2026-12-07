#include <stdint.h>

struct exp_meta {
    uint64_t id;
    char name[64];
};

int load_dataset(const char *path, struct exp_meta *meta) {
    (void)path;
    meta->id = 0;
    return 0;
}
