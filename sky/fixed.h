typedef struct {
    int64_t v;
    int8_t scale;
} fp_t;

static inline fp_t fp_make(int64_t v, int8_t s) {
    fp_t r = {v, s};
    return r;
}
