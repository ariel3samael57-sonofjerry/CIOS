/* paper-only synthetic walk-forward equity curves */
void gen_walkforward_curves(double *eq, int n) {
    for (int i = 0; i < n; i++) eq[i] = (i % 5) ? 1.01 : 0.99;
}
