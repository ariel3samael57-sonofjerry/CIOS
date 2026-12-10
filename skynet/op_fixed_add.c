int skynet_interp_fixed_add(uint64_t a, uint64_t b, uint64_t *out) {
    if (!out) return -1;
    *out = a + b;
    return 0;
}
