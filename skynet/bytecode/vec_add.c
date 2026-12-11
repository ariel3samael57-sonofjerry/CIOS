void vec_add(int32_t *dst, const int32_t *a, const int32_t *b, size_t n) {
    for (size_t i = 0; i < n; i++) {
        dst[i] = a[i] + b[i];
    }
}
