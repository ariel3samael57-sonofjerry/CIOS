double kelly_fraction(double win_prob, double odds_b, double max_dd) {
    double f = win_prob - (1.0 - win_prob) / odds_b;
    if (f < 0.0) f = 0.0;
    if (f > max_dd) f = max_dd;
    return f;
}
