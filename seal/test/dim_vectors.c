#include <seal/dim.h>

static const struct {
    seal_dim_t a;
    seal_dim_t b;
    int compatible;
} dim_vectors[] = {
    {{1,0,0,0}, {1,0,0,0}, 1},
    {{1,0,0,0}, {0,1,0,0}, 0},
    {{0,1,-2,0}, {0,1,-2,0}, 1},
};
