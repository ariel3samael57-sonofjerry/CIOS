void genetic_tune_helper(double *params, int n) {
    for (int i = 0; i < n; i++) params[i] *= 0.99;
}
