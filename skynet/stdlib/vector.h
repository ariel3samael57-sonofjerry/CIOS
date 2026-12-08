typedef struct {
    unsigned dim;
    double v[4];
} skynet_vec;

static inline skynet_vec skynet_vec_new(unsigned d) {
    skynet_vec r = {d, {0}};
    return r;
}
