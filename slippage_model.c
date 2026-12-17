// paper-only slippage sim (C11 freestanding)
double cios_slippage(double price, double vol, double size) {
    if (size <= 0.0) return 0.0;
    double impact = (size / price) * vol * 0.5;
    return impact > 0.01 ? 0.01 : impact;
}
