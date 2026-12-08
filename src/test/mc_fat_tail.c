/* paper-only fat-tail extension */
static double fat_tail_noise(double x, unsigned long seed) {
    unsigned long s = seed * 1103515245UL + 12345;
    double u = (s & 0xffff) / 65536.0 - 0.5;
    return x + u * (u * u * 2.0); /* simple t-like tail */
}
