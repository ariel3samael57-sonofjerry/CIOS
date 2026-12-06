double paper_calmar_custom(const double *pnl, size_t n, size_t win) {
    if (!pnl || n < 2 || win < 2 || win > n) return 0.0;
    double peak = pnl[0], dd = 0.0, maxdd = 0.0;
    for (size_t i = 1; i < win; ++i) {
        if (pnl[i] > peak) peak = pnl[i];
        else if ((dd = peak - pnl[i]) > maxdd) maxdd = dd;
    }
    return (pnl[win-1] - pnl[0]) / (maxdd > 0.0 ? maxdd : 1.0);
}
