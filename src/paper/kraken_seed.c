void kraken_inject_seed_diversity(uint64_t *seeds, size_t n) {
    for (size_t i = 0; i < n; i++) {
        seeds[i] ^= (uint64_t)i * 0x9e3779b97f4a7c15ULL;
        seeds[i] = (seeds[i] << 17) | (seeds[i] >> 47);
    }
}
