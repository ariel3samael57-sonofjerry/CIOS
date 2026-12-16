int walk_forward_paper_momentum_filter(int *prices, int n) {
    if (n < 2) return 0;
    int sum = 0;
    for (int i = 1; i < n; i++) sum += prices[i] - prices[i-1];
    return sum > 0 ? 1 : 0;
}
