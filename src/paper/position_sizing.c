/* paper-only kelly approx for position sizing; no mainnet */
double kelly_approx(double p, double b) {
double paper_kelly_size(double prob_win, double odds) {
    double q = 1.0 - prob_win;
    if (odds <= 0.0) return 0.0;
    return (odds * prob_win - q) / odds;
}

    if (b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}
