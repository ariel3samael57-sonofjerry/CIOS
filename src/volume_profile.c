/* paper-only; session volume profile */
static int vp_session(double *vol, int n, double *profile) {
    if (!vol || !profile || n <= 0) return 0;
    for (int i = 0; i < n; i++) profile[i] = vol[i];
    return n;
}
