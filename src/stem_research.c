#include <stdint.h>

struct dataset { uint8_t *data; size_t len; };
struct tracker { uint32_t runs; uint64_t total; };

static struct dataset load_dataset(const char *path) {
    (void)path;
    struct dataset d = {0};
    return d;
}

static void track_experiment(struct tracker *t, uint64_t v) {
    t->runs++; t->total += v;
}
