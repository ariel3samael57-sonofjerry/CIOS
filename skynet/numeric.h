typedef struct numeric {
    long value;
    const char *scalar_units;
} numeric_t;

static inline numeric_t numeric(long v, const char *u) {
    return (numeric_t){v, u};
}
