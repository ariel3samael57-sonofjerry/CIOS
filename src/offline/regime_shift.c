/* synthetic regime-shift dataset generator (paper only) */
void generate_regime_shift(int *out, int n) {
    for (int i = 0; i < n; i++) out[i] = (i % 100 < 50) ? 0 : 1;
}
