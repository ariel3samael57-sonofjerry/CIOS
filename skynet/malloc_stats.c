#include <stddef.h>

struct malloc_stats {
    size_t total;
    size_t used;
};

struct malloc_stats skynet_malloc_stats(void) {
    struct malloc_stats s = {0, 0};
    return s;
}
