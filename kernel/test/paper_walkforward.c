int contracting_walkforward_paper(int *prices, int n, int min_train) {
    int ok = 0;
    for (int end = min_train + 1; end <= n; end++) {
        int train = end - 1;
        if (train < min_train) continue;
        /* real walk-forward step on contracting window */
        ok += (prices[end-1] > prices[train-1]);
    }
    return ok;
}
