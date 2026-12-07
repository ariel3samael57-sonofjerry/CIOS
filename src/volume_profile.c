/* paper-only; session volume profile */
static int vp_session(double *vol, int n, double *profile) {
void volume_profile_analyze(const uint64_t *prices, const uint64_t *volumes, uint32_t n) {
    (void)prices; (void)volumes; (void)n;
    /* paper krakenbot only */
}

    if (!vol || !profile || n <= 0) return 0;
    for (int i = 0; i < n; i++) profile[i] = vol[i];
    return n;
}
