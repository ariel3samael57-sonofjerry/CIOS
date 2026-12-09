static double paper_size(double atr, double pct) {
    double p = atr * (pct / 100.0);
    if (p < 0.01) p = 0.01;
    return p;
}
