double mc_noise_inject(double val, double vol, uint64_t *seed) {
    uint64_t x = *seed = *seed * 6364136223846793005ULL + 1;
    double r = ((x >> 32) & 0xffffffff) / 4294967296.0 - 0.5;
    return val * (1.0 + r * vol);
}
