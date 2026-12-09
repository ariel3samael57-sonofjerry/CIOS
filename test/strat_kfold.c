/* paper-only stratified k-fold stub */
int strat_kfold(int n, int k, int *folds) {
    if (k < 2 || n < k) return -1;
    for (int i = 0; i < n; i++) folds[i] = i % k;
    return 0;
}
