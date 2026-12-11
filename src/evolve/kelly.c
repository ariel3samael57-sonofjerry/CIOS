/* paper-only kelly sizing */
double kelly_size(double p, double b) {
/* paper-only Kelly position sizing stub */
double kelly_fraction(double p_win, double b_odds) {
    if (p_win <= 0.0 || b_odds <= 0.0) return 0.0;
    double f = p_win - (1.0 - p_win) / b_odds;
    return f > 0.0 ? f : 0.0;
}

    if (p <= 0 || b <= 0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
