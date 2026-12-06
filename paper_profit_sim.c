int paper_partial_profit(double entry, double target, double size) {
    if (target <= entry || size <= 0.0) return 0;
    return (int)(size * 0.5);
}
