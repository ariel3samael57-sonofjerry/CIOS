#include <stdint.h>

uint64_t skynet_dim_tag_propagate(uint64_t tags, int dim) {
    if (dim < 0 || dim > 63) return tags;
    return tags | (1ULL << dim);
}
