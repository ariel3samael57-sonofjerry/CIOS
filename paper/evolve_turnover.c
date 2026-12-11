double evolve_turnover_penalty(double base, double turnover) {
    if (turnover < 0.0) turnover = 0.0;
    return base - (0.05 * turnover);
}
